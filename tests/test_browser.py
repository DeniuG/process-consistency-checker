from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os, tempfile, shutil
p=Path(__file__).resolve().parents[1]
checks=[]
def check(name, cond):
 assert cond,name
 checks.append(name)
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--no-sandbox','--disable-dev-shm-usage'])
 ctx=browser.new_context(offline=True,accept_downloads=True,viewport={'width':1360,'height':1000})
 page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 # Try genuine local HTML first; environment may block local navigation.
 try:
  page.goto((p/'index.html').as_uri(),wait_until='load',timeout=8000)
  page.locator('#mi').wait_for(timeout=2000)
  native=True
 except Exception:
  native=False;page.close();page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.set_content((p/'index.html').read_text())
 page.locator('#lang').select_option('en')
 check('initial four findings',page.locator('#mi').inner_text()=='4')
 check('graph renders both models',page.locator('#graphA svg [data-node]').count()==5 and page.locator('#graphB svg [data-node]').count()==5)
 page.locator('#good').click();check('clean contract',page.locator('#mi').inner_text()=='0')
 page.locator('#graphA [data-node=A2]').click();check('trace counterpart highlighted',page.locator('#graphB [data-node=T2] rect').get_attribute('fill')=='#fce5b5')
 page.locator('#matrixLoad').click();check('matrix rows',page.locator('#catalogBody tr').count()==3 and page.locator('#traceBody tr').count()==3)
 page.locator('#catalogBody tr').nth(1).locator('[data-field=role]').fill('Wrong');page.locator('#audit').click();check('unsaved matrix blocked',page.locator('#status').inner_text().find('apply')>=0)
 page.locator('#matrixApply').click();page.locator('#audit').click();check('edited matrix yields role finding',page.evaluate('last.issues.some(x=>x.code==="ROLE_MISMATCH")'))
 page.locator('#good').click();page.locator('#compare').click();check('structure mode',page.locator('#mc').inner_text()=='—')
 page.locator('#audit').click();check('restored audit',page.locator('#mi').inner_text()=='0')
 page.locator('#catalogCsv').set_input_files({'name':'catalog.csv','mimeType':'text/csv','buffer':'id,role,control,origin\nT1,Склад,false,mapped\nT2,Контроль,true,mapped\nT4,Склад,false,mapped'.encode()});page.wait_for_function('matrixDirty');page.locator('#matrixApply').click();page.locator('#audit').click();check('catalog CSV',page.locator('#mi').inner_text()=='0')
 page.locator('#traceCsv').set_input_files({'name':'trace.csv','mimeType':'text/csv','buffer':b'source,action,targets,control,reason\nA1,replace,T1,false,\nA2,replace,T2,true,\nA3,replace,T4,false,'});page.wait_for_function('matrixDirty');page.locator('#matrixApply').click();page.locator('#audit').click();check('trace CSV',page.locator('#mi').inner_text()=='0')
 page.locator('#raciExample').click();page.locator('#raciLane').check();page.locator('#raciRun').click();check('RACI clean',page.evaluate('raciResult.issues.length===0'))
 page.locator('#raciFile').set_input_files({'name':'raci.csv','mimeType':'text/csv','buffer':b'operation_id,role,assignment\nT1,Wrong,R\nT1,Manager,A\nT1,Other,A\nUNKNOWN,Other,A'});page.wait_for_function('raciRows && raciRows.length===4');page.locator('#raciRun').click();check('RACI defects',page.evaluate("['RACI_UNKNOWN','RACI_ACCOUNTABLE','RACI_RESPONSIBLE','RACI_LANE'].every(k=>raciResult.issues.some(x=>x.code===k))"))
 page.locator('#hierExample').click();page.locator('#hierRun').click();check('hierarchy clean',page.evaluate('hierResult.issues.length===0 && hierResult.models.length===4'))
 page.locator('#hierCsv').set_input_files({'name':'hierarchy.csv','mimeType':'text/csv','buffer':(p/'examples/hierarchy_invalid.csv').read_bytes()});page.wait_for_function('hierRows && hierRows[2].parent_operation==="UNKNOWN"');page.locator('#hierRun').click();check('hierarchy errors',page.evaluate("['H_LEVEL_GAP','H_PARENT_OPERATION'].every(k=>hierResult.issues.some(x=>x.code===k))"))
 result=page.evaluate('''()=>{const A=parseModel(S.A),B=parseModel(S.G),C=S.GC,clone=()=>JSON.parse(JSON.stringify(C));const out={};const has=(c,k)=>audit(A,B,c).issues.some(i=>i.code===k);let c=clone();c.catalog.push({id:'stale',role:'x',control:false,origin:'new'});out.stale=has(c,'CATALOG_STALE');c=clone();c.trace.push({source:'unknown',action:'replace',targets:['T1'],control:false});out.source=has(c,'TRACE_SOURCE');c=clone();c.trace[0].targets=['unknown'];out.target=has(c,'TRACE_TARGET');c=clone();c.catalog[0].origin='new';out.origin=has(c,'ORIGIN_CONFLICT');c=clone();c.trace[0]={source:'A1',action:'retire',targets:[],control:false,reason:'approved retirement'};c.catalog[0].origin='new';out.retire=audit(A,B,c).issues.length===0;c=clone();c.trace[0].targets.push('T4');out.split=audit(A,B,c).issues.length===0;out.flow=parseModel(S.G.replace('targetRef="T1"','targetRef="nope"')).issues.some(x=>x.code==='FLOW_REF');out.lane=parseModel(S.G.replace('<bpmn:flowNodeRef>T4','<bpmn:flowNodeRef>nope')).issues.some(x=>x.code==='LANE_REF');out.ambig=parseModel(S.G.replace('<bpmn:flowNodeRef>T2','<bpmn:flowNodeRef>T1')).issues.some(x=>x.code==='LANE_AMBIGUOUS');try{parseModel(S.G.replace('id="T4"','id="T1"'));out.duplicate=false}catch(e){out.duplicate=true}try{parseModel('<!DOCTYPE x><x/>');out.dtd=false}catch(e){out.dtd=true}out.csv=csvCell('=1+1').startsWith("\\\"'");out.quoted=csvRows('a;b\\n"x;y";"a""b"')[1][0]==='x;y'&&csvRows('a;b\\n"x;y";"a""b"')[1][1]==='a"b';try{importCatalog('id,role,control,origin\\na,x,maybe,new');out.bool=false}catch(e){out.bool=true}return out}''')
 for k,v in result.items():check('engine '+k,v)
 page.locator('#a').set_input_files(p/'examples/as_is.bpmn');page.locator('#b').set_input_files(p/'examples/to_be_corrected.bpmn');page.wait_for_function('Axml && Bxml');page.locator('#compare').click();check('custom BPMN upload',page.locator('#mi').inner_text()=='0');check('RACI invalidated',page.evaluate('raciResult===null'))
 page.locator('#cf').set_input_files(p/'examples/contract_corrected.json');page.wait_for_function("JSON.parse($('ct').value).catalog.length===3");page.locator('#audit').click();check('custom JSON',page.locator('#mi').inner_text()=='0')
 page.locator('#bad').click();page.locator('#matrixLoad').click();page.locator('#lang').select_option('ru');check('RU UI',page.locator('html').get_attribute('lang')=='ru');page.locator('#lang').select_option('en')
 page.locator('#search').fill('CONTROL_MISSING');check('findings filter',page.locator('#issues tr').count()==1);page.locator('#search').fill('')
 # Native download if available, otherwise verify actual Blob payload via spy.
 try:
  with page.expect_download(timeout=2500) as ev:page.locator('#json').click()
  file=ev.value.path();check('native JSON download',len(json.loads(Path(file).read_text())['issues'])==4);download_mode='native'
 except Exception:
  page.evaluate("window.captured=[];URL.createObjectURL=(blob)=>{window.captured.push(blob);return 'blob:test'};HTMLAnchorElement.prototype.click=function(){}")
  page.locator('#json').click();check('JSON export payload',page.evaluate('async()=>JSON.parse(await captured[0].text()).issues.length===4'));download_mode='blob spy'
 page.locator('#matrixLoad').click();page.locator('#catalogBody').scroll_into_view_if_needed();page.screenshot(path=str(p/'preview_matrix.png'));page.locator('#graphA').scroll_into_view_if_needed();page.locator('#graphA [data-node=A2]').click();page.screenshot(path=str(p/'preview.png'))
 page.set_viewport_size({'width':390,'height':844});check('mobile no page overflow',page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
 check('no JS errors',not errors);browser.close()
(p/'tests/results.json').write_text(json.dumps({'checks':checks,'native_file_navigation':native,'download_mode':download_mode},indent=2));print(len(checks),'PASS',native,download_mode)
