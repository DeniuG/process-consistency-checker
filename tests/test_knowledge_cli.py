from pathlib import Path
import subprocess,sys,json,tempfile
p=Path(__file__).resolve().parents[1];checks=[]
with tempfile.TemporaryDirectory() as td:
 out=Path(td)/'report.json';bad=Path(td)/'bad.json';review=Path(td)/'review.json'
 def run(args, expected, name, test=None):
  r=subprocess.run([sys.executable,str(p/'knowledge_cli.py'),*args],capture_output=True,text=True,cwd=p)
  assert r.returncode==expected,(name,r.returncode,r.stderr)
  if test:assert test(json.loads(r.stdout)),name
  checks.append(name)
 f='examples/governance_v6.json';k='examples/knowledge_v8.json';g='examples/knowledge_compatible_v8.json'
 run([f,k],1,'conflict exit and report',lambda x:x['status']=='CONFLICT' and len(x['findings'])==2)
 run([f,g],0,'compatible exit',lambda x:x['status']=='NO_CONFLICT_IN_DECLARED_SCOPE')
 run([f,k,'--fail-on','never'],0,'report-only exit')
 b=json.loads((p/k).read_text());b['revision']='V0';bad.write_text(json.dumps(b));run([f,str(bad)],2,'wrong revision rejected')
 b=json.loads((p/g).read_text());b['rules']=[];review.write_text(json.dumps(b));run([f,str(review),'--fail-on','review'],1,'review threshold')
 run([f,str(review)],0,'default threshold excludes warnings')
 run([f,k,'--output',str(out)],1,'file report with conflict');assert json.loads(out.read_text())['status']=='CONFLICT'
 before=out.read_bytes();run([f,g,'--output',str(out)],2,'refuse overwrite');assert out.read_bytes()==before
(p/'tests/results_knowledge_cli.json').write_text(json.dumps({'passed':len(checks),'checks':checks},indent=2));print('Knowledge CLI:',len(checks),'passed')
