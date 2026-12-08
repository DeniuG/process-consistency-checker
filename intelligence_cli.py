#!/usr/bin/env python3
"""Local v7 candidate search, modality checks and migration preview. Does not modify inputs."""
import argparse, json, os, shutil, sys
from pathlib import Path

def load(path):
    if path.stat().st_size>20_000_000: raise ValueError('Input exceeds 20 MB: '+str(path))
    return json.loads(path.read_text(encoding='utf-8-sig'))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path,help='Governance JSON')
    parser.add_argument('--output',type=Path)
    sub=parser.add_subparsers(dest='mode',required=True)
    m=sub.add_parser('match');m.add_argument('--from-kind',required=True);m.add_argument('--to-kind',required=True);m.add_argument('--threshold',type=float,default=.65)
    sub.add_parser('conflicts')
    mig=sub.add_parser('migration-preview');mig.add_argument('--workspace',required=True,type=Path);mig.add_argument('--target',required=True);mig.add_argument('--actor',required=True);mig.add_argument('--confirm-same-project',action='store_true',required=True)
    args=parser.parse_args()
    try:
        data={'project':load(args.project),'mode':args.mode}
        if args.output and args.output.exists():raise ValueError('Output already exists; choose a different path')
        if args.mode=='match':data.update(source=args.from_kind,target=args.to_kind,threshold=args.threshold)
        elif args.mode=='migration-preview':data.update(workspace=load(args.workspace),target=args.target,actor=args.actor)
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--disable-dev-shm-usage'])
            ctx=browser.new_context(offline=True);ctx.route('**/*',lambda route:route.abort());page=ctx.new_page();page.set_content(Path(__file__).with_name('index.html').read_text(encoding='utf-8'))
            result=page.evaluate('''d=>{const p=validateGovernance(d.project);let result;if(d.mode==='match')result=intelCandidates(p,d.source,d.target,d.threshold);else if(d.mode==='conflicts')result=intelConflicts(p);else{const w=validateWorkspace(d.workspace),source=w.versions.find(v=>v.id===p.source.id),target=w.versions.find(v=>v.id===d.target);if(!source||JSON.stringify(source)!==JSON.stringify(p.source)||!target)throw Error('Workspace must contain exact source and target revisions');result=intelMigrate(p,target,d.actor).report;}return {schema:'pcc-intelligence-report/1',mode:d.mode,source:p.source.id,result};}''',data)
            browser.close()
        text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
        if args.output:
            with args.output.open('x',encoding='utf-8') as f:f.write(text)
        else:sys.stdout.write(text)
        return 0
    except Exception as e:
        print('Input or execution error: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
