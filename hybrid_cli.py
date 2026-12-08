#!/usr/bin/env python3
"""Run the browser's finite-domain solver or deterministic candidate extractor offline."""
import argparse,json,os,shutil,sys
from pathlib import Path
from knowledge_cli import load

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('project',type=Path);p.add_argument('pack',type=Path);p.add_argument('--extract',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
 try:
  if a.output and a.output.exists():raise ValueError('Output exists')
  d={'project':load(a.project),'pack':load(a.pack)}
  if a.extract:
   if a.extract.stat().st_size>400000:raise ValueError('Text too large')
   d['text']=a.extract.read_text(encoding='utf-8-sig')
  from playwright.sync_api import sync_playwright
  with sync_playwright() as pw:
   b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--disable-dev-shm-usage']);ctx=b.new_context(offline=True);ctx.route('**/*',lambda route:route.abort());page=ctx.new_page();page.set_content(Path(__file__).with_name('index.html').read_text(encoding='utf-8'));report=page.evaluate('d=>d.text===undefined?hyAudit(d.project,d.pack):hyExtract(d.project,d.pack,d.text)',d);b.close()
  out=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
  if a.output:
   with a.output.open('x',encoding='utf-8') as f:f.write(out)
  else:sys.stdout.write(out)
  return {'SAT':0,'UNSAT':1,'UNKNOWN_LIMIT':3}.get(report.get('status'),0)
 except Exception as e:print('Input or execution error: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
