/* v9: bounded, exact finite-domain solver. No eval, external dependencies or automatic changes. */
const HY_SCHEMA='pcc-hybrid/1', HY_MAX_STATES=100000, HY_MAX_WORK=5000000;
function hyAssert(ok,msg){if(!ok)throw Error(msg)}
function hyObj(x){return x!==null&&typeof x==='object'&&!Array.isArray(x)}
function hyId(x){return typeof x==='string'&&/^[A-Za-z][A-Za-z0-9_.-]{0,79}$/.test(x)&&!['constructor','prototype'].includes(x)}
function hyInt(x){return Number.isSafeInteger(x)&&Math.abs(x)<=1000000}
function hyValidate(p,pack){
 p=validateGovernance(p);hyAssert(hyObj(pack)&&pack.schema===HY_SCHEMA&&pack.revision===p.source.id,'Invalid hybrid pack or revision mismatch');
 hyAssert(Array.isArray(pack.variables)&&pack.variables.length>=1&&pack.variables.length<=12,'Expected 1–12 variables');
 hyAssert(Array.isArray(pack.rules)&&pack.rules.length>=1&&pack.rules.length<=60,'Expected 1–60 rules');
 const vars=new Map(),ids=new Set(),req=new Set(p.source.snapshot.requirements.filter(r=>r.status==='approved').map(r=>r.id));let states=1,nodes=0;
 const variables=pack.variables.map(v=>{hyAssert(hyObj(v)&&hyId(v.id)&&!vars.has(v.id)&&['integer','enum'].includes(v.kind),'Invalid or duplicate variable');let values;
 if(v.kind==='integer'){hyAssert(hyInt(v.min)&&hyInt(v.max)&&v.max>=v.min&&v.max-v.min<1000,'Integer domain must contain 1–1000 values within ±1e6');values=Array.from({length:v.max-v.min+1},(_,i)=>v.min+i)}
 else{hyAssert(Array.isArray(v.values)&&v.values.length>=1&&v.values.length<=100&&v.values.every(x=>typeof x==='string'&&x.trim().length>0&&x.length<=100)&&new Set(v.values).size===v.values.length,'Invalid enum domain');values=[...v.values]}
 states*=values.length;const rec={id:v.id,kind:v.kind,values};vars.set(v.id,rec);return rec});
 function ast(e,depth=0){hyAssert(hyObj(e)&&depth<=8&&++nodes<=1000,'Invalid or oversized formula');const op=e.op;
 if(['all','any'].includes(op)){hyAssert(Array.isArray(e.args)&&e.args.length>=1&&e.args.length<=20,'Expected 1–20 arguments');return {op,args:e.args.map(x=>ast(x,depth+1))}}
 if(op==='not')return {op,arg:ast(e.arg,depth+1)};
 if(op==='implies')return {op,if:ast(e.if,depth+1),then:ast(e.then,depth+1)};
 if(op==='is'){hyAssert(vars.has(e.var)&&vars.get(e.var).kind==='enum'&&vars.get(e.var).values.includes(e.value),'Invalid enum reference/value');return {op,var:e.var,value:e.value}}
 if(op==='linear'){hyAssert(['<=','<','>=','>','==','!='].includes(e.cmp)&&hyInt(e.rhs)&&hyObj(e.terms)&&Object.keys(e.terms).length>=1&&Object.keys(e.terms).length<=12,'Invalid linear expression');const terms=Object.entries(e.terms);hyAssert(terms.every(([k,v])=>vars.has(k)&&vars.get(k).kind==='integer'&&hyInt(v)&&v!==0),'Invalid coefficient or numeric variable');return {op,cmp:e.cmp,rhs:e.rhs,terms}}
 throw Error('Unsupported operator: '+String(op));}
 const rules=pack.rules.map(r=>{hyAssert(hyObj(r)&&hyId(r.id)&&!ids.has(r.id)&&req.has(r.requirement),'Invalid rule ID or approved requirement reference');ids.add(r.id);return {id:r.id,requirement:r.requirement,expr:ast(r.expr)}});
 return {variables,rules,states,nodes,revision:p.source.id};
}
function hyEval(e,a){switch(e.op){case'all':return e.args.every(x=>hyEval(x,a));case'any':return e.args.some(x=>hyEval(x,a));case'not':return !hyEval(e.arg,a);case'implies':return !hyEval(e.if,a)||hyEval(e.then,a);case'is':return a[e.var]===e.value;case'linear':{let v=0;for(const [k,c] of e.terms)v+=a[k]*c;switch(e.cmp){case'<=':return v<=e.rhs;case'<':return v<e.rhs;case'>=':return v>=e.rhs;case'>':return v>e.rhs;case'==':return v===e.rhs;case'!=':return v!==e.rhs}}}throw Error('Invalid compiled formula')}
function hyAudit(p,pack){const m=hyValidate(p,pack),base={schema:'pcc-hybrid-report/1',revision:m.revision,states:m.states,ruleCount:m.rules.length,examined:0,witness:null,core:[],scenarios:[],note:'Finite declared domains only. No proof of real-world feasibility, requirement completeness or Design Gate approval.'};
 if(m.states>HY_MAX_STATES||m.states*m.nodes>HY_MAX_WORK)return {...base,status:'UNKNOWN_LIMIT',recommendation:'Reduce domains or split independent rule groups; no satisfiability claim.'};
 const masks=new Set(),neg=new Map(),a=Object.create(null),bits=m.rules.map((_,i)=>1n<<BigInt(i));let count=0,witness=null;
 function visit(i){if(i<m.variables.length){const v=m.variables[i];for(const x of v.values){a[v.id]=x;visit(i+1)}return}count++;let mask=0n;for(let j=0;j<m.rules.length;j++)if(!hyEval(m.rules[j].expr,a))mask|=bits[j];masks.add(mask);if(mask===0n&&witness===null)witness={...a};if(mask!==0n&&(mask&(mask-1n))===0n&&!neg.has(mask))neg.set(mask,{...a})}
 visit(0);base.examined=count;
 if(witness!==null){base.witness=witness;base.scenarios=m.rules.map((r,i)=>({rule:r.id,requirement:r.requirement,kind:neg.has(bits[i])?'isolated_violation':'no_isolated_violation',assignment:neg.get(bits[i])??null}));return {...base,status:'SAT',recommendation:'Review witness and generated negative scenarios; validate domains and business interpretation.'}}
 // A subset is unsatisfiable iff every explored assignment violates at least one member.
 let core=bits.reduce((x,b)=>x|b,0n);for(const b of bits){const sub=core&~b;if([...masks].every(f=>(f&sub)!==0n))core=sub}
 base.core=m.rules.filter((_,i)=>(core&bits[i])!==0n).map(r=>({id:r.id,requirement:r.requirement}));return {...base,status:'UNSAT',recommendation:'Review the listed inclusion-minimal conflicting rules together; do not automatically change requirements.'};
}
// Deliberately narrow candidate grammar: one explicit integer comparison per whole line.
function hyExtract(p,pack,text){const m=hyValidate(p,pack);hyAssert(typeof text==='string'&&text.length<=100000,'Text exceeds 100,000 characters');const vars=new Map(m.variables.map(v=>[v.id,v])),req=new Set(p.source.snapshot.requirements.filter(r=>r.status==='approved').map(r=>r.id));const candidates=[],skipped=[];const lines=text.split(/\r?\n/);hyAssert(lines.length<=1000,'At most 1000 lines');
 const re=/^([A-Za-z][A-Za-z0-9_.-]{0,79})\s*:\s*([A-Za-z][A-Za-z0-9_.-]{0,79})\s*(<=|>=|==|!=|<|>|must be at most|must be at least|не более|не менее)\s*(-?\d+)\s*\.?$/i;
 const ops={'must be at most':'<=','must be at least':'>=','не более':'<=','не менее':'>='};
 lines.forEach((source,i)=>{if(!source.trim())return;const r=source.trim().match(re);if(!r||!req.has(r[1])||vars.get(r[2])?.kind!=='integer'||!hyInt(Number(r[4]))){skipped.push({line:i+1,source,reason:'Unsupported or unknown requirement/variable/value'});return}const cmp=ops[r[3].toLowerCase()]||r[3];candidates.push({line:i+1,source,rule:{id:'TEXT-'+(i+1),requirement:r[1],expr:{op:'linear',terms:{[r[2]]:1},cmp,rhs:Number(r[4])}}})});return {schema:'pcc-hybrid-candidates/1',revision:m.revision,candidates,skipped,note:'Unconfirmed candidates only. Compare every source and confirm explicitly.'};}
// Imported candidate reports are untrusted; bind each proposal to exact current source text.
function hyReviewCandidates(p,pack,text,report){const m=hyValidate(p,pack);hyAssert(hyObj(report)&&report.schema==='pcc-hybrid-candidates/1'&&report.revision===m.revision&&Array.isArray(report.candidates)&&report.candidates.length<=1000,'Invalid candidate report or revision mismatch');hyAssert(typeof text==='string'&&text.length<=100000,'Source text too large');const lines=text.split(/\r?\n/),ids=new Set(),existing=new Set(pack.rules.map(r=>r.id));const candidates=report.candidates.map(c=>{hyAssert(hyObj(c)&&Number.isSafeInteger(c.line)&&c.line>=1&&c.line<=lines.length&&c.source===lines[c.line-1]&&(!Object.hasOwn(c,'quote')||typeof c.quote==='string'&&c.quote.trim()&&c.source.includes(c.quote)),'Candidate source does not match the current text');const r=c.rule;hyAssert(hyObj(r)&&hyId(r.id)&&!ids.has(r.id)&&!existing.has(r.id)&&hyObj(r.expr)&&r.expr.op==='linear'&&hyObj(r.expr.terms)&&Object.keys(r.expr.terms).length===1&&Object.values(r.expr.terms)[0]===1,'Invalid, duplicate or already applied candidate');hyValidate(p,{...pack,rules:[r]});ids.add(r.id);return {line:c.line,source:c.source,rule:{id:r.id,requirement:r.requirement,expr:{op:'linear',terms:{...r.expr.terms},cmp:r.expr.cmp,rhs:r.expr.rhs}}}});return {schema:'pcc-hybrid-candidates/1',revision:m.revision,candidates,skipped:[],note:'Imported candidate references and source text validated, not the meaning. Human review required.'}}
