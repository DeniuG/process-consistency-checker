from pathlib import Path
import subprocess,sys,tempfile,json,os,shutil,random,time
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p));from smt_backend import solve
checks=[]
def check(n,c):
 assert c,n
 checks.append(n)
with tempfile.TemporaryDirectory() as td:
 t=Path(td);base=[sys.executable,str(p/'platform_cli.py')];pr=p/'examples/governance_v6.json';kn=p/'examples/knowledge_v8.json';hy=p/'examples/hybrid_v9.json'
 def run(*a):return subprocess.run(base+list(map(str,a)),capture_output=True,text=True,cwd=p)
 out=t/'bundle.json';r=run('audit',pr,'--knowledge',kn,'--hybrid',hy,'--smt','--output',out);check('UNSAT blocked',r.returncode==1);x=json.loads(out.read_text());check('Z3 core',set(x['report']['smt']['core'])=={'TOTAL','PROCESS','QUEUE'});check('agreement',x['report']['solver_agreement'] is True);check('digest valid',run('verify',out).returncode==0);check('replay',run('verify',out,'--replay').returncode==0);before=out.read_bytes();check('no overwrite',run('audit',pr,'--output',out).returncode==2 and out.read_bytes()==before);x['report']['status']='READY_FOR_REVIEW';bad=t/'bad.json';bad.write_text(json.dumps(x));check('tampering detected',run('verify',bad).returncode==1)
 good=p/'examples/hybrid_compatible_v9.json';kp=p/'examples/knowledge_compatible_v8.json';r=run('audit',pr,'--knowledge',kp,'--hybrid',good,'--smt');check('SAT witness',json.loads(r.stdout)['report']['smt']['status']=='SAT');check('missing not ready',run('audit',pr).returncode==1);check('invalid data rejected',run('audit',pr,'--hybrid',pr).returncode==2)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--no-sandbox']);page=b.new_page(offline=True);page.set_content((p/'index.html').read_text());d={'project':json.loads(pr.read_text()),'pack':json.loads(good.read_text())};rng=random.Random(610);rows=[]
 for i in range(24):
  x=json.loads(json.dumps(d));q=x['pack'];q['rules'][0]['expr']['rhs']=rng.randint(0,20);q['rules'][1]['expr']['rhs']=rng.randint(0,10);q['rules'][2]['expr']['rhs']=rng.randint(0,10);q['variables'][0]['min']=-3 if i%2 else 0
  a=time.perf_counter();old=page.evaluate('d=>hyAudit(d.project,d.pack)',x);old_ms=(time.perf_counter()-a)*1000;m=page.evaluate('d=>hyValidate(d.project,d.pack)',x);a=time.perf_counter();z=solve(m);z_ms=(time.perf_counter()-a)*1000;check(f'crosscheck {i+1}',old['status']==z['status']);
  if z['status']=='SAT':check(f'witness {i+1}',page.evaluate('d=>hyValidate(d.project,d.pack).rules.every(r=>hyEval(r.expr,d.witness))',{**x,'witness':z['witness']}))
  rows.append({'case':i+1,'states':old['states'],'finite':old['status'],'smt':z['status'],'finite_ms_including_browser_ipc':round(old_ms,3),'smt_ms_including_native_setup':round(z_ms,3)})
 d['pack']['variables'][0]['max']=999;d['pack']['variables'][1]['max']=999;old=page.evaluate('d=>hyAudit(d.project,d.pack)',d);z=solve(page.evaluate('d=>hyValidate(d.project,d.pack)',d));check('large domain symbolic SAT',old['status']=='UNKNOWN_LIMIT' and z['status']=='SAT');rows.append({'case':'large','states':old['states'],'finite':old['status'],'smt':z['status']});b.close()
(p/'tests/results_platform_cli.json').write_text(json.dumps({'passed':len(checks),'checks':checks,'benchmark':rows},indent=2)+'\n');print('PASS',len(checks))
