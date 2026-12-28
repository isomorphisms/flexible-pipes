// Search adapter for the host JS runner. Provide tools in scope.
// Replay with saved manifests when the provider is unavailable.
async function batch(domains) {
 for(let i=0;i<domains.length;i+=4){
 await Promise.all(domains.slice(i,i+4).map(async domain=>{
 const q='site:'+domain+' philosophy PHIL syllabus readings assignments filetype:pdf';
 const r=await tools.mcp__codex_apps__search_service_web_run({system2_search_query:[{q}],n_tokens:2800});
 const urls=[...new Set(r.content.flatMap(b=>Array.from((b.text||'').matchAll(/\((https?:\/\/[^\n]+?)\)\n【/g),m=>m[1].split('#')[0])))];
 const row=JSON.stringify({domain,q,urls});
 await tools.exec_command({cmd:"cat >> run/discovery.jsonl <<'END'\n"+row+"\nEND"});
 }))
 }
}
async function secondBatch(domains) {
 for(let i=0;i<domains.length;i+=4){
 await Promise.all(domains.slice(i,i+4).map(async domain=>{
 const q='site:'+domain+' "syllabus" "philosophy" "grading" Plato weekly readings -catalog -bulletin';
 const r=await tools.mcp__codex_apps__search_service_web_run({system2_search_query:[{q}],n_tokens:2800});
 const urls=[...new Set(r.content.flatMap(b=>Array.from((b.text||'').matchAll(/\((https?:\/\/[^\n]+?)\)\n【/g),m=>m[1].split('#')[0])))];
 const row=JSON.stringify({domain,q,urls});
 await tools.exec_command({cmd:"cat >> run/extra.jsonl <<'END'\n"+row+"\nEND"});
 }))
 }
}
export {batch,secondBatch};
