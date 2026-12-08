from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os,shutil
p=Path(__file__).resolve().parents[1]; checks=[]
def check(name,cond):
 assert cond,name
 checks.append(name)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(offline=True,accept_downloads=True,viewport={'width':1360,'height':1000});ctx.route('**/*',lambda r:r.abort());page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((p/'index.html').read_text());page.locator('#lang').select_option('en');page.locator('#govDemo').click();page.locator('#hyDemo').click();page.locator('#hyRun').click()
 check('version 9',page.locator('#edition').inner_text()=='10.0');check('UNSAT',page.evaluate('hyReport.status==="UNSAT"'));check('242 states',page.evaluate('hyReport.examined===242'));check('3-rule core',page.evaluate('hyReport.core.map(r=>r.id).join(",")==="TOTAL,PROCESS,QUEUE"'))
 check('core is inclusion-minimal',page.evaluate('''()=>{let x=hyRead();x.rules=x.rules.filter(r=>hyReport.core.some(c=>c.id===r.id));return x.rules.every((r,i)=>hyAudit(govNeed(),{...x,rules:x.rules.filter((_,j)=>i!==j)}).status==='SAT')}'''))
 with page.expect_download() as e:page.locator('#hyExport').click()
 report=json.loads(Path(e.value.path()).read_bytes());check('real report',report['status']=='UNSAT');(p/'examples/hybrid_report_v9.json').write_text(json.dumps(report,indent=2)+'\n');page.locator('#hybrid9').screenshot(path=str(p/'preview_hybrid.png'))
 with page.expect_download() as e:page.locator('#hySave').click()
 check('validated pack download',json.loads(Path(e.value.path()).read_bytes())['schema']=='pcc-hybrid/1')
 page.locator('#hyCompatible').click();check('old report cleared',page.locator('#hyExport').is_disabled());page.locator('#hyRun').click();check('SAT',page.evaluate('hyReport.status==="SAT"'));check('witness satisfies all',page.evaluate('hyValidate(govNeed(),hyRead()).rules.every(r=>hyEval(r.expr,hyReport.witness))'));check('negative scenarios correct',page.evaluate('''()=>{let m=hyValidate(govNeed(),hyRead());return hyReport.scenarios.every(s=>s.assignment===null||m.rules.every(r=>hyEval(r.expr,s.assignment)===(r.id!==s.rule)))}'''))
 check('all, any, not',page.evaluate('''()=>{let x=hyRead();x.rules[0].expr={op:'all',args:[{op:'any',args:[{op:'is',var:'mode',value:'normal'},{op:'is',var:'mode',value:'maintenance'}]},{op:'not',arg:{op:'linear',cmp:'<',terms:{processing_time:1},rhs:0}}]};return hyAudit(govNeed(),x).status==='SAT'}'''))
 check('integer semantics',page.evaluate('''()=>{let x=hyRead();x.rules=[{id:'HALF',requirement:'REQ-01',expr:{op:'linear',terms:{processing_time:2},cmp:'==',rhs:1}}];return hyAudit(govNeed(),x).status==='UNSAT'}'''))
 check('strict bounds',page.evaluate('''()=>{let x=hyRead();x.rules=[{id:'STRICT',requirement:'REQ-01',expr:{op:'linear',terms:{processing_time:1},cmp:'>',rhs:10}}];return hyAudit(govNeed(),x).status==='UNSAT'}'''))
 check('limit unknown',page.evaluate('''()=>{let x=hyRead();x.variables[0].max=999;x.variables[1].max=999;let r=hyAudit(govNeed(),x);return r.status==='UNKNOWN_LIMIT'&&r.examined===0}'''))
 for name,edit in [('revision',"x.revision='bad'"),('duplicate variable','x.variables.push(x.variables[0])'),('unknown variable',"x.rules[0].expr.terms={bad:1}"),('noninteger coefficient','x.rules[0].expr.terms.processing_time=0.1'),('invalid requirement',"x.rules[0].requirement='bad'"),('unsupported op',"x.rules[0].expr.op='eval'"),('duplicate rules','x.rules.push(x.rules[0])'),('invalid enum','x.variables[2].values=["x","x"]')]:
  check('reject '+name,page.evaluate("()=>{let x=hyRead();"+edit+";try{hyAudit(govNeed(),x);return false}catch{return true}}"))
 page.locator('#hyExtract').click();check('two candidates',page.evaluate('hyCandidatesReport.candidates.length===2'));check('one skipped',page.evaluate('hyCandidatesReport.skipped.length===1'));check('source preserved',page.evaluate('hyCandidatesReport.candidates[1].source.includes("не менее")'));check('no automatic addition',page.evaluate('hyRead().rules.length===4'))
 with page.expect_download() as e:page.locator('#hyCandidatesExport').click()
 check('candidate download',len(json.loads(Path(e.value.path()).read_bytes())['candidates'])==2);
 check('import candidate source verified',page.evaluate('hyReviewCandidates(govNeed(),hyRead(),$("hyText").value,hyCandidatesReport).candidates.length===2'))
 check('reject altered source',page.evaluate('''()=>{let x=structuredClone(hyCandidatesReport);x.candidates[0].source='fake';try{hyReviewCandidates(govNeed(),hyRead(),$('hyText').value,x);return false}catch{return true}}'''))
 page.locator('#hyCandidates button').first.click();check('explicit confirm',page.evaluate('hyRead().rules.length===5&&hyRead().rules[4].id==="TEXT-1"'));check('stale report cleared',page.locator('#hyExport').is_disabled());page.locator('#lang').select_option('ru');check('Russian UI', 'Гибридное' in page.locator('#hybrid9 h3').inner_text());page.set_viewport_size({'width':390,'height':844});check('mobile no document overflow',page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'));check('no page errors',not errors);b.close()
(p/'tests/results_v9.json').write_text(json.dumps({'passed':len(checks),'checks':checks},indent=2)+'\n');print('PASS',len(checks))
