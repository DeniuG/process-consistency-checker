from pathlib import Path
from playwright.sync_api import sync_playwright
from make_xlsx_fixture import make
import json, tempfile, shutil, os, subprocess, sys
p=Path(__file__).resolve().parents[1]; checks=[]
def check(name,cond):
 assert cond,name
 checks.append(name)
with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
 tmp=Path(td);make(tmp/'formula.xlsx',True)
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--disable-dev-shm-usage']);ctx=browser.new_context(offline=True,accept_downloads=True,viewport={'width':1360,'height':1000});page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((p/'index.html').read_text());page.locator('#lang').select_option('en');page.locator('#good').click();page.locator('#reqGood').click();page.locator('#reqRun').click()
 check('clean requirements',page.evaluate('reqResult.issues.length===0 && reqResult.counts.declared_verified===3 && reqResult.counts.process_mapped===2'))
 check('general requirement needs no operation',page.evaluate('reqResult.matrix[2].operations.length===0'))
 page.locator('#reqBad').click();page.locator('#reqRun').click();check('defect fixture 10 findings',page.evaluate('reqResult.issues.length===10'));check('bad verification coverage',page.locator('#reqV').inner_text()=='0/3')
 page.locator('#requirementsAudit').scroll_into_view_if_needed();page.screenshot(path=str(p/'preview_requirements.png'))
 page.locator('#ruleExample').evaluate('(e)=>e.click()');page.locator('#reqRun').click();check('custom condition and operator',page.evaluate('reqResult.issues.some(i=>i.code==="CUSTOM_ACCEPTANCE_DETAIL")'))
 page.locator('#customRules').evaluate('(e)=>{e.value="[{\\"id\\":\\"CUSTOM_EVAL\\",\\"field\\":\\"title\\",\\"operator\\":\\"eval\\",\\"severity\\":\\"error\\"}]";e.dispatchEvent(new Event("input"))}');page.locator('#reqRun').click();check('reject unknown operator',page.locator('#reqStatus').inner_text().startswith('Invalid custom rule'))
 page.locator('#reqGood').click();page.locator('#reqRun').click();page.locator('#bad').click();check('TO-BE change invalidates requirements',page.evaluate('reqResult===null'))
 page.locator('#good').click();page.locator('#xlsxFile').set_input_files(p/'examples/project_registers.xlsx');page.wait_for_function('workbook3!==null');check('native XLSX 4 sheets',page.locator('#xlsxSheet option').count()==4)
 for i,target in enumerate(['reqFile','linksFile','testFile','raciFile']):
  page.locator('#xlsxSheet').select_option(str(i));page.locator('#xlsxTarget').select_option(target);page.locator('#xlsxImport').click();page.wait_for_function("$('xlsxStatus').textContent.startsWith('Worksheet sent')")
  check('import sheet '+target,page.evaluate({'reqFile':'reqRows.length===3','linksFile':'linkRows.length===3','testFile':'testRows.length===3','raciFile':'raciRows.length===6'}[target]))
 page.locator('#reqRun').click();check('XLSX yields clean audit',page.evaluate('reqResult.issues.length===0'));page.locator('#raciRun').click();check('XLSX RACI clean',page.evaluate('raciResult.issues.length===0'))
 with page.expect_download() as ev:page.locator('#projectExport').click()
 report=json.loads(Path(ev.value.path()).read_text());check('combined download modules',report['modules']['requirements']['counts']['declared_verified']==3 and report['modules']['process']['issues']==[] and report['modules']['hierarchy'] is None)
 page.locator('#xlsxFile').set_input_files(tmp/'formula.xlsx');page.wait_for_function('workbook3!==null');page.locator('#xlsxTarget').select_option('reqFile');page.locator('#xlsxImport').click();page.wait_for_function("$('xlsxStatus').textContent.startsWith('Formula cells')");check('reject formula workbook',True)
 page.locator('#xlsxFile').set_input_files({'name':'bad.xlsx','mimeType':'application/zip','buffer':b'not an xlsx'});page.wait_for_function('workbook3===null && $("xlsxImport").disabled');check('reject invalid XLSX',True)
 page.locator('#b').set_input_files(p/'examples/to_be_di.bpmn');page.wait_for_function('Bxml.includes("BPMNDiagram")');page.locator('#compare').click();page.locator('#diMode').check();check('DI original geometry',page.locator('#graphB svg[data-layout=di]').count()==1 and page.locator('#graphB [data-node=T2]').get_attribute('transform')=='translate(250 100)');check('DI missing falls back',page.locator('#diStatusA').inner_text().startswith('Automatic layout'))
 page.locator('#graphB').scroll_into_view_if_needed();page.screenshot(path=str(p/'preview_di.png'))
 page.locator('#lang').select_option('ru');check('RU audit section',page.locator('#requirementsAudit h2').inner_text()=='Аудит требований и верификации');page.set_viewport_size({'width':390,'height':844});check('mobile no overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'));check('no JS errors',not errors)
 browser.close()
 # CLI exit codes and shared-engine consistency
 base=[sys.executable,str(p/'cli.py'),'--as-is',str(p/'examples/as_is.bpmn'),'--to-be',str(p/'examples/to_be_corrected.bpmn'),'--contract',str(p/'examples/contract_corrected.json')]
 def run(args):return subprocess.run(base+args,capture_output=True,text=True,cwd=p)
 args=['--requirements','examples/requirements.csv','--links','examples/requirement_links.csv','--tests','examples/verification_tests.csv','--raci','examples/raci.csv','--hierarchy','examples/hierarchy.csv','--hierarchy-models',*[f'examples/L{i}.bpmn' for i in range(4)]]
 res=run(args);check('CLI clean all four modules',res.returncode==0 and json.loads(res.stdout)['summary']=={'errors':0,'warnings':0})
 bad=['--requirements','examples/requirements_invalid.csv','--links','examples/requirement_links_invalid.csv','--tests','examples/verification_tests_invalid.csv'];res=run(bad);check('CLI detects findings / exit 1',res.returncode==1 and len(json.loads(res.stdout)['modules']['requirements']['issues'])==10);check('CLI fail-on never',run(bad+['--fail-on','never']).returncode==0);check('CLI incomplete inputs / exit 2',run(['--requirements','examples/requirements.csv']).returncode==2)
(p/'tests/results_v3.json').write_text(json.dumps({'checks':checks,'count':len(checks),'browser':'Chromium offline; injected HTML','cli':'offline Chromium via Playwright'},indent=2));print(len(checks),'PASS')
