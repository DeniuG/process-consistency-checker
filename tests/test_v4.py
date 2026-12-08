from pathlib import Path
from playwright.sync_api import sync_playwright
import json, tempfile, shutil, os, subprocess, sys, zipfile
from xml.sax.saxutils import escape
p=Path(__file__).resolve().parents[1]; checks=[]
def check(name, cond):
 assert cond,name
 checks.append(name)
def make_docx(path):
 ns='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
 def para(x):return '<w:p><w:r><w:t>'+escape(x)+'</w:t></w:r></w:p>'
 rows=[['id','title','priority','status','scope','source','acceptance'],['REQ-01','Receive order','must','approved','process','SPEC-1','Order recorded']]
 tbl='<w:tbl>'+''.join('<w:tr>'+''.join('<w:tc>'+para(v)+'</w:tc>' for v in r)+'</w:tr>' for r in rows)+'</w:tbl>'
 with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
  z.writestr('word/document.xml',f'<w:document xmlns:w="{ns}"><w:body>'+para('REQ-99: Draft audit')+para('Unstructured paragraph')+tbl+'</w:body></w:document>')
with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
 tmp=Path(td);make_docx(tmp/'requirements.docx')
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--disable-dev-shm-usage']);ctx=browser.new_context(offline=True,accept_downloads=True,viewport={'width':1360,'height':1000});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((p/'index.html').read_text());page.locator('#lang').select_option('en');page.locator('#impactExample').click()
 check('example modified two objects',page.evaluate('impact4.changes.length===2'))
 check('removed evidence edge',page.evaluate('impact4.link_changes.length===1 && impact4.link_changes[0].status==="removed"'))
 check('impact includes operation via trace',page.evaluate('impact4.review.some(x=>x.kind==="operation"&&x.id==="T2"&&x.distance===1)'))
 check('removed evidence review',page.evaluate('impact4.review.some(x=>x.kind==="evidence"&&x.id==="REPORT-02"&&x.state==="removed")'))
 check('unrelated requirement excluded',page.evaluate('!impact4.review.some(x=>x.id==="REQ-01")'))
 check('graph renders',page.locator('#impactGraph svg [data-trace-node]').count()>=2)
 page.locator('#impactFocus').select_option(value='["test","TEST-02"]');check('removed edge visible',page.locator('#impactGraph path[stroke-dasharray="5 4"]').count()==1)
 page.locator('#impactGraph').scroll_into_view_if_needed();page.screenshot(path=str(p/'preview_impact.png'))
 with page.expect_download() as ev:page.locator('#baseSave4').click()
 b=Path(ev.value.path()).read_bytes();(tmp/'baseline.json').write_bytes(b);check('snapshot download',json.loads(b)['schema']=='pcc-project-snapshot/1')
 with page.expect_download() as ev:page.locator('#impactJson').click()
 check('impact download',json.loads(Path(ev.value.path()).read_bytes())['changes'][0]['id']=='REQ-02')
 with page.expect_download() as ev:page.locator('#impactHtml').click()
 html=Path(ev.value.path()).read_text();check('HTML report export', 'Change and impact review' in html and 'REQ-02' in html and 'Not run' in html)
 check('HTML escapes unsafe text',page.evaluate('htmlAuditReport({modules:{x:{issues:[{code:"<script>alert(1)</script>",id:"X",severity:"error",detail:"<img src=x>"}]} }},null).includes("&lt;script&gt;") && !htmlAuditReport({modules:{x:{issues:[{code:"<script>"}]} }},null).includes("<script>")'))
 page.locator('#policyExample4').click();page.locator('#policyRun4').click();check('policy across current snapshot registers',page.evaluate('policy4.issues.length===1 && policy4.issues[0].id==="TEST-02"'))
 check('invalid snapshot policy operator rejected',page.evaluate('''()=>{try{snapshotPolicies(current4,[{id:'POLICY_BAD',register:'operations',field:'role',operator:'eval',severity:'error'}]);return false}catch(e){return true}}'''))
 check('policy same_as and conditional filters',page.evaluate('''()=>{let r=snapshotPolicies(current4,[{id:'POLICY_MATCH',register:'requirements',field:'id',operator:'same_as',value:'source',severity:'warning',when:{field:'priority',equals:'must'}}]);return r.issues.length===2}'''))
 with page.expect_download() as ev:page.locator('#projectExport').click()
 j=json.loads(Path(ev.value.path()).read_bytes());check('combined report impact and policies',j['impact']['changes'][0]['id']=='REQ-02' and j['modules']['snapshot_policies']['issues'][0]['id']=='TEST-02')
 # unchanged, added/removed entity, trace regrouping and validation
 check('identical snapshots no changes',page.evaluate('compareSnapshots(baseline4,baseline4).review.length===0'))
 check('added and removed entities',page.evaluate('''()=>{let x=structuredClone(baseline4);x.requirements[0].id='REQ-NEW';x.links[0].requirement_id='REQ-NEW';return compareSnapshots(baseline4,x).changes.filter(c=>c.kind==='requirement').length===2}'''))
 check('regrouped trace rows detected',page.evaluate('''()=>{let x=structuredClone(baseline4);let r=x.links.shift();x.links.push({...r,operation_id:''},{...r,test_id:''});let y=compareSnapshots(baseline4,x);return y.link_changes.length===0&&y.trace_row_changes.length===3&&y.review.length>0}'''))
 check('duplicate snapshot rejects',page.evaluate('''()=>{let x=structuredClone(baseline4);x.tests.push(x.tests[0]);try{validateSnapshot(x);return false}catch(e){return true}}'''))
 check('dangling snapshot rejects',page.evaluate('''()=>{let x=structuredClone(baseline4);x.links[0].operation_id='NOPE';try{validateSnapshot(x);return false}catch(e){return true}}'''))
 page.locator('#baseFile4').set_input_files(tmp/'baseline.json');page.wait_for_function('baseline4!==null');check('snapshot upload invalidates compare',page.evaluate('impact4===null'))
 page.locator('#good').click();page.locator('#reqGood').click();page.locator('#currentCapture4').click();check('policy stale result invalidated',page.evaluate('policy4===null'));page.locator('#impactRun').click();check('capture current clean',page.evaluate('impact4.changes.length===0'))
 page.locator('#docFile4').set_input_files(tmp/'requirements.docx');page.wait_for_function('document4!==null');check('DOCX text and table',page.evaluate('document4.paragraphs.length===2&&document4.tables.length===1'))
 page.locator('#docStage4').click();check('DOCX candidates draft',page.evaluate('JSON.parse($("docEdit4").value)[0].status==="draft"'))
 page.locator('#docApply4').click();check('DOCX applies explicitly',page.evaluate('reqRows.length===1&&reqRows[0].id==="REQ-99"&&reqResult===null'))
 page.locator('#docSource4').select_option('0');page.locator('#docStage4').click();page.locator('#docApply4').click();check('DOCX table preserves declared fields',page.evaluate('reqRows[0].id==="REQ-01"&&reqRows[0].status==="approved"'))
 page.locator('#docxIntake').scroll_into_view_if_needed();page.screenshot(path=str(p/'preview_docx.png'))
 page.locator('#docFile4').set_input_files({'name':'bad.docx','mimeType':'application/zip','buffer':b'not zip'});page.wait_for_function('document4===null && $("docStage4").disabled');check('invalid DOCX rejected',page.evaluate('$("docApply4").disabled'))
 page.locator('#lang').select_option('ru');check('RU heading',page.locator('#impactWorkbench h2').inner_text()=='Анализ изменений и их влияния');page.set_viewport_size({'width':390,'height':844});check('mobile no overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'));check('no JS errors',not errors);browser.close()
 base=[sys.executable,str(p/'cli.py'),'--as-is','examples/as_is.bpmn','--to-be','examples/to_be_corrected.bpmn','--contract','examples/contract_corrected.json','--requirements','examples/requirements.csv','--links','examples/requirement_links.csv','--tests','examples/verification_tests.csv']
 res=subprocess.run(base+['--baseline-snapshot',str(tmp/'baseline.json'),'--snapshot-output',str(tmp/'current.json'),'--html-output',str(tmp/'report.html'),'--snapshot-policies','examples/snapshot_policies.json'],cwd=p,capture_output=True,text=True)
 check('CLI impact and report',res.returncode==0 and json.loads(res.stdout)['impact']['changes']==[] and json.loads(res.stdout)['modules']['snapshot_policies']['issues']==[] and (tmp/'report.html').exists() and (tmp/'current.json').exists())
(p/'tests/results_v4.json').write_text(json.dumps({'checks':checks,'count':len(checks),'browser':'offline Chromium; injected HTML; native downloads'},indent=2));print(len(checks),'PASS')
