#!/usr/bin/env python3
"""Audit committed workspace versions using the same offline browser engine."""
import argparse,json,os,shutil,sys
from pathlib import Path

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('workspace',type=Path);p.add_argument('--current',required=True);p.add_argument('--baseline');p.add_argument('--depth',type=int,choices=range(1,6),default=2);p.add_argument('--rules',type=Path);p.add_argument('--output',type=Path);p.add_argument('--fail-on',choices=['error','warning','never'],default='error');a=p.parse_args()
 try:
  from playwright.sync_api import sync_playwright
  def read(path,limit):
   if path.stat().st_size>limit:raise ValueError('Input too large: '+str(path))
   return json.loads(path.read_text(encoding='utf-8-sig'))
  data={'workspace':read(a.workspace,20_000_000),'rules':read(a.rules,1_000_000) if a.rules else [],'current':a.current,'baseline':a.baseline,'depth':a.depth}
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--disable-dev-shm-usage']);ctx=browser.new_context(offline=True);ctx.route('**/*',lambda route:route.abort());page=ctx.new_page();page.set_content(Path(__file__).with_name('index.html').read_text(encoding='utf-8'))
   result=page.evaluate('''d=>{const w=validateWorkspace(d.workspace),cur=w.versions.find(v=>v.id===d.current),base=w.versions.find(v=>v.id===d.baseline);if(!cur||(d.baseline&&!base))throw Error('Unknown version ID');return {version:'5.0',active:cur.id,comparison:base?workspaceCompare(base,cur,d.depth):null,audit:{version:cur.id,cross:crossPolicies(cur,d.rules),quality:requirementQuality(cur)}}}''',data);browser.close()
  issues=result['audit']['cross']['issues']+result['audit']['quality']['issues'];result['summary']={'errors':sum(x['severity']=='error' for x in issues),'warnings':sum(x['severity']=='warning' for x in issues)};out=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
  if a.output:a.output.write_text(out,encoding='utf-8')
  else:sys.stdout.write(out)
  return int(a.fail_on!='never' and bool(result['summary']['errors'] or (a.fail_on=='warning' and result['summary']['warnings'])))
 except Exception as e:print('Input or execution error: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
