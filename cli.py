#!/usr/bin/env python3
"""Run the same browser audit engine in an offline headless Chromium process."""
import argparse, json, os, shutil, sys
from pathlib import Path

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--as-is',required=True,type=Path);p.add_argument('--to-be',required=True,type=Path)
    for key in ['contract','raci','hierarchy','requirements','links','tests','custom-rules']:
        p.add_argument('--'+key,type=Path)
    p.add_argument('--hierarchy-models',nargs='+',type=Path);p.add_argument('--raci-lane',action='store_true')
    p.add_argument('--baseline-snapshot',type=Path);p.add_argument('--snapshot-policies',type=Path);p.add_argument('--snapshot-output',type=Path);p.add_argument('--html-output',type=Path);p.add_argument('--output',type=Path);p.add_argument('--fail-on',choices=['error','warning','never'],default='error')
    a=p.parse_args(argv)
    try:
        from playwright.sync_api import sync_playwright
        def read(path):
            if path is None:return None
            if path.stat().st_size>5_000_000:raise ValueError(f'File exceeds 5 MB: {path}')
            return path.read_text(encoding='utf-8-sig')
        if bool(a.hierarchy)!=bool(a.hierarchy_models):raise ValueError('Provide both hierarchy manifest and model files')
        if any([a.requirements,a.links,a.tests,a.custom_rules,a.baseline_snapshot,a.snapshot_output,a.snapshot_policies]) and not all([a.requirements,a.links,a.tests]):raise ValueError('Provide requirements, links and tests together')
        models=a.hierarchy_models or []
        if len(models)>30 or len({x.name for x in models})!=len(models) or sum(x.stat().st_size for x in models)>20_000_000:raise ValueError('Hierarchy limit: 30 unique files / 20 MB')
        data={'a':read(a.as_is),'b':read(a.to_be),'contract':read(a.contract),'raci':read(a.raci),'lane':a.raci_lane,'hierarchy':read(a.hierarchy),'models':[[x.name,read(x)] for x in models],'requirements':read(a.requirements),'links':read(a.links),'tests':read(a.tests),'rules':read(a.custom_rules),'baseline':read(a.baseline_snapshot),'policies':read(a.snapshot_policies),'snapshot':bool(a.snapshot_output),'html':bool(a.html_output)}
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--disable-dev-shm-usage'])
            ctx=browser.new_context(offline=True);ctx.route('**/*',lambda route:route.abort());page=ctx.new_page()
            page.set_content(Path(__file__).with_name('index.html').read_text(encoding='utf-8'))
            report=page.evaluate('''d=>{const A=parseModel(d.a),B=parseModel(d.b);const modules={process:audit(A,B,d.contract!==null?JSON.parse(d.contract):null),raci:null,hierarchy:null,requirements:null};if(d.raci!==null)modules.raci={issues:raciAudit(B,records(d.raci,['operation_id','role','assignment']),d.lane),lane_convention:d.lane};if(d.hierarchy!==null)modules.hierarchy={issues:hierarchyAudit(new Map(d.models.map(([n,x])=>[n,parseModel(x)])),records(d.hierarchy,['model','level','parent_model','parent_operation']))};if(d.requirements!==null)modules.requirements=requirementAudit(B,records(d.requirements,REQ_HEADERS),records(d.links,LINK_HEADERS),records(d.tests,TEST_HEADERS),d.rules!==null?JSON.parse(d.rules):[]);const snapshot=d.baseline!==null||d.snapshot||d.policies!==null?makeSnapshot(B,records(d.requirements,REQ_HEADERS),records(d.links,LINK_HEADERS),records(d.tests,TEST_HEADERS),'CLI current'):null;const impact=d.baseline!==null?compareSnapshots(JSON.parse(d.baseline),snapshot):null;if(d.policies!==null)modules.snapshot_policies=snapshotPolicies(snapshot,JSON.parse(d.policies));else modules.snapshot_policies=null;const report={version:'4.0',modules,impact,note:'Modules not run are null. Evidence references are declarations.'};return {report,snapshot,html:d.html?htmlAuditReport(report,impact):null}}''',data)
            browser.close()
        result=report;report=result['report']
        if a.snapshot_output:a.snapshot_output.write_text(json.dumps(result['snapshot'],ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        if a.html_output:a.html_output.write_text(result['html'],encoding='utf-8')
        issues=[i for m in report['modules'].values() if m is not None for i in m['issues']]
        report['summary']={'errors':sum(i['severity']=='error' for i in issues),'warnings':sum(i['severity']=='warning' for i in issues)}
        out=json.dumps(report,ensure_ascii=False,indent=2)+'\n'
        if a.output:a.output.write_text(out,encoding='utf-8')
        else:sys.stdout.write(out)
        print(f"Audit: {report['summary']['errors']} errors, {report['summary']['warnings']} warnings",file=sys.stderr)
        return 1 if a.fail_on!='never' and (report['summary']['errors'] or a.fail_on=='warning' and report['summary']['warnings']) else 0
    except Exception as e:
        print(f'Input or execution error: {e}',file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
