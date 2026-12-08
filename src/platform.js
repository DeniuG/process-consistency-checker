/* v10 combined review, not approval. */
function platformAudit(project,knowledge=null,hybrid=null){
 const p=validateGovernance(project),gate=govGate(p),graph=knGraphAudit(p),text=intelConflicts(p);
 const k=knowledge===null?null:knAudit(p,knowledge),h=hybrid===null?null:hyAudit(p,hybrid);
 const approved=p.source.snapshot.requirements.filter(r=>r.status==='approved').map(r=>r.id);
 const declared=new Set([...(knowledge?.rules||[]),...(hybrid?.rules||[])].map(r=>r.requirement));
 const unformalized=approved.filter(id=>!declared.has(id));
 const conditions=[{id:'governance',status:gate.status==='BLOCKED'?'BLOCK':gate.status==='READY_FOR_REVIEW'?'PASS':'REVIEW',detail:gate.status},
 {id:'graph',status:graph.some(f=>f.severity==='error')?'BLOCK':graph.length?'REVIEW':'PASS',detail:graph.length+' findings'},
 {id:'knowledge',status:!k?'MISSING':k.status==='CONFLICT'?'BLOCK':k.status==='REVIEW_REQUIRED'?'REVIEW':'PASS',detail:k?.status||'No pack'},
 {id:'hybrid',status:!h?'MISSING':h.status==='UNSAT'?'BLOCK':h.status==='SAT'?'PASS':'REVIEW',detail:h?.status||'No pack'},
 {id:'formal_coverage',status:approved.length&&!unformalized.length?'PASS':'REVIEW',detail:(approved.length-unformalized.length)+'/'+approved.length+' approved IDs represented'},
 {id:'text_candidates',status:text.total?'REVIEW':'PASS',detail:text.total+' possible conflicts'}];
 const status=conditions.some(c=>c.status==='BLOCK')?'BLOCKED':conditions.some(c=>c.status!=='PASS')?'REVIEW_REQUIRED':'READY_FOR_REVIEW';
 return {schema:'pcc-platform-report/1',version:'10.0',revision:p.source.id,status,conditions,coverage:{approved,unformalized},gate,graph,text,knowledge:k,hybrid:h,note:'Combined review of declared governance and formal packs only. Not approval, proof of completeness, independent evidence verification, or a fresh BPMN/RACI/decomposition audit.'};
}
