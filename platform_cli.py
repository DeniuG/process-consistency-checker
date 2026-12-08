#!/usr/bin/env python3
"""Integrated audit, optional Z3 and reproducible evidence bundles."""
import argparse, hashlib, json, os, shutil, sys
from pathlib import Path
from knowledge_cli import load
ROOT=Path(__file__).resolve().parent

def canonical(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
def digest(x): return hashlib.sha256(canonical(x)).hexdigest()
def engine_digest(): return hashlib.sha256((ROOT/'index.html').read_bytes()).hexdigest()
def evaluate(d, use_smt=False, timeout=3000):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or shutil.which('chromium') or None,args=['--disable-dev-shm-usage','--no-sandbox']);ctx=b.new_context(offline=True);ctx.route('**/*',lambda r:r.abort());page=ctx.new_page();page.set_content((ROOT/'index.html').read_text(encoding='utf-8'))
        report=page.evaluate('d=>platformAudit(d.project,d.knowledge,d.hybrid)',d)
        if use_smt:
            if d['hybrid'] is None: raise ValueError('--smt requires a hybrid pack')
            from smt_backend import solve
            m=page.evaluate('d=>hyValidate(d.project,d.hybrid)',d);smt=solve(m,timeout)
            if smt['status']=='SAT' and not page.evaluate('d=>hyValidate(d.project,d.hybrid).rules.every(r=>hyEval(r.expr,d.witness))',{**d,'witness':smt['witness']}): raise RuntimeError('SMT witness failed independent evaluator')
            old=report['hybrid']['status']; new=smt['status']; agreement=old==new if old in ('SAT','UNSAT') and new in ('SAT','UNSAT') else None
            report['smt']=smt;report['solver_agreement']=agreement
            # Never override a finite solver limit or contradictory result silently.
            if agreement is False: report['status']='BLOCKED'
            elif new=='UNSAT': report['status']='BLOCKED'
            elif new=='UNKNOWN' and report['status']!='BLOCKED': report['status']='REVIEW_REQUIRED'
        b.close()
    return report

def bundle(d,report,options):
    content={'schema':'pcc-evidence/1','engine_sha256':engine_digest(),'options':options,'inputs':d,'report':report}
    return {**content,'sha256':digest(content)}
def verify(x):
    if not isinstance(x,dict) or x.get('schema')!='pcc-evidence/1': raise ValueError('Invalid evidence bundle')
    content={k:v for k,v in x.items() if k!='sha256'}
    return isinstance(x.get('sha256'),str) and digest(content)==x['sha256']
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('audit');a.add_argument('project',type=Path);a.add_argument('--knowledge',type=Path);a.add_argument('--hybrid',type=Path);a.add_argument('--smt',action='store_true');a.add_argument('--timeout',type=int,default=3000);a.add_argument('--output',type=Path)
    v=sub.add_parser('verify');v.add_argument('bundle',type=Path);v.add_argument('--replay',action='store_true')
    args=p.parse_args()
    try:
        if args.command=='verify':
            x=load(args.bundle);valid=verify(x);r={'digest_valid':valid,'engine_matches':x.get('engine_sha256')==engine_digest()}
            if args.replay and valid and r['engine_matches']:
                fresh=evaluate(x['inputs'],**x['options']);r['replay_matches']=fresh==x['report']
            elif args.replay: r['replay_matches']=False
            print(json.dumps(r));return 0 if valid and (not args.replay or r.get('replay_matches')) else 1
        if args.output and args.output.exists(): raise ValueError('Output exists')
        d={'project':load(args.project),'knowledge':load(args.knowledge) if args.knowledge else None,'hybrid':load(args.hybrid) if args.hybrid else None}; opts={'use_smt':args.smt,'timeout':args.timeout};r=evaluate(d,**opts);out=json.dumps(bundle(d,r,opts),ensure_ascii=False,indent=2)+'\n'
        if args.output:
            with args.output.open('x',encoding='utf-8') as f:f.write(out)
        else: print(out,end='')
        return {'READY_FOR_REVIEW':0,'BLOCKED':1,'REVIEW_REQUIRED':3}[r['status']]
    except Exception as e: print('Input or execution error: '+str(e),file=sys.stderr);return 2
if __name__=='__main__': sys.exit(main())
