"""Z3 via its C API; only internally generated SMT-LIB is accepted."""
import ctypes as C, ctypes.util, importlib.util, re
from pathlib import Path

def library():
    candidates=[]
    spec=importlib.util.find_spec('z3')
    if spec and spec.origin:
        d=Path(spec.origin).parent
        candidates.extend(str(p) for p in (d/'lib').glob('*z3*') if p.suffix in ('.so','.dll','.dylib'))
    if ctypes.util.find_library('z3'): candidates.append(ctypes.util.find_library('z3'))
    for path in candidates:
        try: return C.CDLL(path)
        except OSError: pass
    raise RuntimeError('Z3 library unavailable: install z3-solver')

def query(script):
    lib=library(); ptr=C.c_void_p
    def fn(name,args,ret=None):
        f=getattr(lib,name); f.argtypes=args; f.restype=ret; return f
    mk=fn('Z3_mk_config',[],ptr); ctxmake=fn('Z3_mk_context',[ptr],ptr); dc=fn('Z3_del_config',[ptr]); delete=fn('Z3_del_context',[ptr]); ev=fn('Z3_eval_smtlib2_string',[ptr,C.c_char_p],C.c_char_p)
    callback=C.CFUNCTYPE(None,ptr,C.c_int); errors=[]; handler=callback(lambda ctx,code:errors.append(code)); sethandler=fn('Z3_set_error_handler',[ptr,callback]); version=fn('Z3_get_full_version',[],C.c_char_p)().decode()
    cfg=mk(); ctx=ctxmake(cfg); dc(cfg)
    try:
        sethandler(ctx,handler); raw=ev(ctx,script.encode()).decode()
        if errors or '(error' in raw: raise RuntimeError('Z3 rejected generated query: '+raw[:500])
        return raw.strip(),version
    finally: delete(ctx)

def numeral(n): return str(n) if n>=0 else f'(- {-n})'

def compile_model(m,timeout=3000):
    if not 1<=timeout<=10000: raise ValueError('timeout must be 1–10000 ms')
    names={v['id']:f'v{i}' for i,v in enumerate(m['variables'])}; variables={v['id']:v for v in m['variables']}
    lines=[f'(set-option :timeout {timeout})','(set-option :produce-unsat-cores true)']
    for v in m['variables']:
        n=names[v['id']]; lo,hi=(min(v['values']),max(v['values'])) if v['kind']=='integer' else (0,len(v['values'])-1)
        lines.extend([f'(declare-const {n} Int)',f'(assert (and (>= {n} {numeral(lo)}) (<= {n} {numeral(hi)})))'])
    def expr(e):
        op=e['op']
        if op in ('all','any'): return '('+('and' if op=='all' else 'or')+' '+' '.join(map(expr,e['args']))+')'
        if op=='not': return f"(not {expr(e['arg'])})"
        if op=='implies': return f"(=> {expr(e['if'])} {expr(e['then'])})"
        if op=='is': return f"(= {names[e['var']]} {variables[e['var']]['values'].index(e['value'])})"
        if op=='linear':
            parts=[f'(* {numeral(c)} {names[k]})' for k,c in e['terms']]; lhs=parts[0] if len(parts)==1 else '(+ '+' '.join(parts)+')'; rhs=numeral(e['rhs']); cmp=e['cmp']
            return f'(not (= {lhs} {rhs}))' if cmp=='!=' else f'({"=" if cmp=="==" else cmp} {lhs} {rhs})'
        raise ValueError('Unsupported operator')
    for i,r in enumerate(m['rules']): lines.append(f'(assert (! {expr(r["expr"])} :named r{i}))')
    return '\n'.join(lines)+'\n',names

def solve(m,timeout=3000):
    script,names=compile_model(m,timeout); raw,version=query(script+'(check-sat)'); status=raw.splitlines()[0]
    result={'schema':'pcc-smt-report/1','backend':'Z3','backend_version':version,'status':{'sat':'SAT','unsat':'UNSAT','unknown':'UNKNOWN'}.get(status),'timeout_ms_per_query':timeout,'witness':None,'core':[], 'note':'Same declared finite domains as v9; symbolic solving. Core is not guaranteed minimal.'}
    if not result['status']: raise RuntimeError('Unexpected Z3 response')
    if status=='sat':
        raw,_=query(script+'(check-sat)\n(get-value ('+' '.join(names.values())+'))')
        if not raw.startswith('sat\n'): raise RuntimeError('Z3 model unavailable')
        values={k:int(n or '-'+neg) for k,n,neg in re.findall(r'\((v\d+)\s+(?:(\d+)|\(-\s+(\d+)\))\)',raw)}
        if len(values)!=len(names): raise RuntimeError('Incomplete Z3 model')
        result['witness']={v['id']:values[names[v['id']]] if v['kind']=='integer' else v['values'][values[names[v['id']]]] for v in m['variables']}
    elif status=='unsat':
        raw,_=query(script+'(check-sat)\n(get-unsat-core)'); result['core']=[m['rules'][int(i)]['id'] for i in re.findall(r'\br(\d+)\b',raw)]
    return result
