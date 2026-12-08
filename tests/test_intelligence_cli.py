from pathlib import Path
import subprocess,sys,json,tempfile
p=Path(__file__).resolve().parents[1];checks=[]
with tempfile.TemporaryDirectory() as td:
 out=Path(td)/'report.json'
 def run(args, expected, name, test=None):
  r=subprocess.run([sys.executable,str(p/'intelligence_cli.py'),*args],capture_output=True,text=True,cwd=p)
  assert r.returncode==expected,(name,r.returncode,r.stderr)
  if test:assert test(json.loads(r.stdout)),name
  checks.append(name)
 f='examples/governance_v6.json';ws='examples/workspace_v5.json';m=['migration-preview','--workspace',ws,'--target','V1','--actor','Reviewer','--confirm-same-project']
 run([f,'match','--from-kind','custom_interface','--to-kind','document'],0,'match report',lambda x:x['mode']=='match' and 'rows' in x['result'])
 run([f,'conflicts'],0,'conflicts report',lambda x:x['mode']=='conflicts' and 'total' in x['result'])
 run([f,*m],0,'migration preview',lambda x:x['result']['to']=='V1' and x['result']['from']=='V2')
 run([f,'match','--from-kind','risk','--to-kind','risk'],2,'invalid match rejected')
 run([f,'--output',str(out),'conflicts'],0,'file export')
 before=out.read_bytes();run([f,'--output',str(out),'conflicts'],2,'refuse overwrite');assert out.read_bytes()==before
 run([f,'migration-preview','--workspace',ws,'--target','V2','--actor','Reviewer','--confirm-same-project'],2,'same revision rejected')
(p/'tests/results_intelligence_cli.json').write_text(json.dumps({'passed':len(checks),'checks':checks},indent=2));print('CLI:',len(checks),'passed')
