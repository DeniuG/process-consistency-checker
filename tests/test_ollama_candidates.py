from pathlib import Path
import sys,json,unittest.mock as mock
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p));from ollama_candidates import check_candidates,request_candidates
checks=[]
def check(n,c):
 assert c,n
 checks.append(n)
lines=['REQ-01: processing_time must be at most 5'];r={'line':1,'requirement':'REQ-01','variable':'processing_time','cmp':'<=','rhs':5,'quote':'must be at most 5'}
def run(c):return check_candidates({'candidates':[c]},lines,{'REQ-01'},{'processing_time'})
check('valid candidate',run(r)[0]['rule']['expr']['rhs']==5)
for k,v in [('line',2),('quote','fabricated'),('rhs',True),('requirement','UNKNOWN'),('variable','UNKNOWN'),('cmp','eval')]:
 try:run({**r,k:v});passed=False
 except ValueError:passed=True
 check('reject '+k,passed)
check('deduplicate',len(check_candidates({'candidates':[r,r]},lines,{'REQ-01'},{'processing_time'}))==1)
with mock.patch('ollama_candidates.http.client.HTTPConnection') as conn:
 response=conn.return_value.getresponse.return_value;response.status=200;response.read.return_value=json.dumps({'done':True,'response':json.dumps({'candidates':[r]})}).encode();a=request_candidates('local-model','test');check('mock structured response',a['candidates']==[r]);check('loopback only',conn.call_args.args==('127.0.0.1',11434));check('request schema and endpoint',conn.return_value.request.call_args.args==('POST','/api/generate') and json.loads(conn.return_value.request.call_args.kwargs['body'])['stream'] is False);response.status=302
 try:request_candidates('local-model','test');passed=False
 except ValueError:passed=True
 check('reject redirect',passed)
(p/'tests/results_ollama_mock.json').write_text(json.dumps({'passed':len(checks),'checks':checks,'note':'Mocked HTTP; no live local model'},indent=2)+'\n');print('PASS',len(checks))
