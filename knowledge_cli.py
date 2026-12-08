#!/usr/bin/env python3
"""Evaluate explicit project constraints locally, using the browser's v8 knowledge engine."""
import argparse, json, os, shutil, sys
from pathlib import Path

def load(path):
    if path.stat().st_size>20_000_000: raise ValueError('Input exceeds 20 MB: '+str(path))
    return json.loads(path.read_text(encoding='utf-8-sig'))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path,help='Governance JSON')
    parser.add_argument('pack',type=Path,help='Knowledge JSON')
    parser.add_argument('--output',type=Path)
    parser.add_argument('--fail-on',choices=['conflict','review','never'],default='conflict')
    args=parser.parse_args()
    try:
        if args.output and args.output.exists(): raise ValueError('Output already exists; choose a different path')
        data={'project':load(args.project),'pack':load(args.pack)}
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--disable-dev-shm-usage'])
            ctx=browser.new_context(offline=True);ctx.route('**/*',lambda route:route.abort());page=ctx.new_page();page.set_content(Path(__file__).with_name('index.html').read_text(encoding='utf-8'))
            report=page.evaluate('d=>knAudit(d.project,d.pack)',data);browser.close()
        text=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
        if args.output:
            with args.output.open('x',encoding='utf-8') as f:f.write(text)
        else:sys.stdout.write(text)
        if args.fail_on=='never':return 0
        return int(report['status']=='CONFLICT' or args.fail_on=='review' and report['status']=='REVIEW_REQUIRED')
    except Exception as e:
        print('Input or execution error: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
