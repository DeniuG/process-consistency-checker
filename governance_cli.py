#!/usr/bin/env python3
"""Evaluate a portable PCC v6 governance project offline with the browser engine."""
import argparse, json, os, shutil, sys
from pathlib import Path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path)
    parser.add_argument('--output',type=Path)
    parser.add_argument('--report-only',action='store_true',help='Return 0 for valid input even when not ready')
    args=parser.parse_args()
    try:
        if args.project.stat().st_size>20_000_000: raise ValueError('Input exceeds 20 MB')
        data=json.loads(args.project.read_text(encoding='utf-8-sig'))
        if args.output and args.output.exists(): raise ValueError('Output already exists; choose a different path')
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--disable-dev-shm-usage'])
            ctx=browser.new_context(offline=True);ctx.route('**/*',lambda route:route.abort());page=ctx.new_page()
            page.set_content(Path(__file__).with_name('index.html').read_text(encoding='utf-8'))
            report=page.evaluate('''d=>{const p=validateGovernance(d);return {schema:'pcc-gate-report/1',source:p.source.id,name:p.name,gate:govGate(p),issues:p.issues,checks:p.checks,rules:p.rules}}''',data)
            browser.close()
        text=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
        if args.output:
            with args.output.open('x',encoding='utf-8') as f:f.write(text)
        else:sys.stdout.write(text)
        return 0 if args.report_only or report['gate']['status']=='READY_FOR_REVIEW' else 1
    except Exception as e:
        print('Input or execution error: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
