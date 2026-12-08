from pathlib import Path
import subprocess,sys,tempfile,json
p=Path(__file__).resolve().parents[1]; checks=[]
def check(n,c):
 assert c,n
 checks.append(n)
with tempfile.TemporaryDirectory() as td:
 t=Path(td)
 base=[sys.executable,str(p/'hybrid_cli.py'),str(p/'examples/governance_v6.json')]
 def run(pack,*opts):return subprocess.run(base+[str(pack),*map(str,opts)],capture_output=True,text=True,cwd=p)
 bad=p/'examples/hybrid_v9.json';good=p/'examples/hybrid_compatible_v9.json';a=run(bad);check('UNSAT exit 1',a.returncode==1 and json.loads(a.stdout)['status']=='UNSAT')
 a=run(good);check('SAT exit 0',a.returncode==0 and json.loads(a.stdout)['status']=='SAT');(p/'examples/hybrid_compatible_report_v9.json').write_text(a.stdout)
 x=json.loads(good.read_text());x['variables'][0]['max']=999;x['variables'][1]['max']=999;large=t/'large.json';large.write_text(json.dumps(x));a=run(large);check('limit exit 3',a.returncode==3 and json.loads(a.stdout)['status']=='UNKNOWN_LIMIT')
 x['revision']='invalid';large.write_text(json.dumps(x));check('invalid exit 2',run(large).returncode==2)
 output=t/'report.json';check('output creation',run(good,'--output',output).returncode==0 and output.exists());before=output.read_bytes();check('no overwrite',run(bad,'--output',output).returncode==2 and output.read_bytes()==before)
 a=run(good,'--extract',p/'examples/hybrid_source_v9.txt');check('candidate extraction',a.returncode==0 and len(json.loads(a.stdout)['candidates'])==2)
(p/'tests/results_hybrid_cli.json').write_text(json.dumps({'passed':len(checks),'checks':checks},indent=2)+'\n');print('PASS',len(checks))
