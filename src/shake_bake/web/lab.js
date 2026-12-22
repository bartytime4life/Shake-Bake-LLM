"use strict";
const $ = id => document.getElementById(id), view = $("view");
const json = x => JSON.stringify(x,null,2), key = () => crypto.randomUUID().replaceAll("-","");
let snapshot, token, db, data, cases, presets, pending, tab="compare", cid=location.hash.slice(1), left, right, busy=false;
function add(parent,tag,text,cls) {
  const node=document.createElement(tag);
  if(text!==undefined) node.textContent=text;
  if(cls) node.className=cls;
  parent.append(node);
  return node;
}
const box=(parent,cls="panel")=>add(parent,"div",undefined,cls);
function btn(parent,label,fn,cls) {
  const b=add(parent,"button",label,cls);
  b.onclick=()=>guard(fn);
  return b;
}
function detail(parent,title,value,open=false) {
  const el=add(parent,"details"); el.open=open;
  add(el,"summary",title);
  if(value!==undefined) add(el,"pre",typeof value==="string"?value:json(value));
  return el;
}
function field(parent,name,value="",type="text") {
  const label=add(parent,"label",name);
  const el=add(label,type==="area"?"textarea":"input");
  if(type==="area") el.rows=5;
  else el.type=type;
  el.spellcheck=false; el.value=value; return el;
}
function select(parent,name,rows,id,change) {
  const el=add(add(parent,"label",name),"select");
  for(const [value,label] of rows) el.add(new Option(label,value));
  if(rows.some(r=>r[0]===id)) el.value=id;
  if(change) el.onchange=()=>change(el.value);
  return el;
}
const get=id=>data.revisions.find(r=>r.id===id);
const label=r=> (r.payload.design||r.payload.input?.text||"Attachment").slice(0,65)+" · v"+r.revision+" · "+r.id.slice(0,6);
const options=rows=>rows.map(r=>[r.id,label(r)]);
const stamp=r=>new Date(r.created).toLocaleString();
const name=r=>r.payload.identity.model+" · "+r.payload.outcome+" · "+r.id.slice(0,6);
const known=x=>x??"Unknown";
async function guard(fn) {
  if(busy) return;
  busy=true; $("status").textContent="";
  try { await fn(); } catch(e) { $("status").textContent="Check your entries and refresh history before retrying. "+e.message; window.scrollTo(0,0); }
  finally { busy=false; }
}
async function api(body) {
  const res=await fetch("/api/lab",{method:"POST",headers:{"Content-Type":"application/json","X-SB-CSRF":token},body:JSON.stringify(body)});
  const raw=await res.text(), result=JSON.parse(raw);
  if(res.ok && body.action==="read") snapshot=raw;
  if(!res.ok) throw Error(result.error);
  return result;
}
async function refresh() {
  db=await api({action:"read"}); data=db.tables;
  cases=data.revisions.filter(r=>r.kind==="case").reverse();
  presets=data.revisions.filter(r=>r.kind==="preset").reverse();
  pending=data.contributions.filter(r=>!data.decisions.some(d=>d.contribution_id===r.id));
  if(!cases.some(r=>r.id===cid)) cid=cases[0]?.id;
  render();
}
async function write(body) {
  const result=await api(body);
  if(result.case || body.kind==="case" || body.action==="attempt") {
    cid=result.case||body.case||result.id; left=result.id; right=null; tab="compare";
  }
  await refresh(); $("status").textContent="Saved locally · "+(result.revision_id||result.id||result.decision_id||cid).slice(0,8);
  window.scrollTo(0,0);
}
function render() {
  $("summary").textContent=cases.length+" case revisions  ·  "+data.attempts.length+" attempts  ·  "+pending.length+" pending";
  document.querySelectorAll("nav button").forEach(b=>{
    b.classList.toggle("active",b.dataset.tab===tab);
    b.setAttribute("aria-pressed",b.dataset.tab===tab);
  });
  view.replaceChildren(); ({compare,library,history:timeline,review,benchmarks})[tab]();
}
function go(t) {tab=t; $("status").textContent=""; render();}
function focusAttempt(row) {
  cid=row.case_id; left=row.id; right=null; go("compare"); window.scrollTo(0,0);
}
function compare() {
  if(!cases.length) {
    const empty=box(view); add(empty,"h2","Start with a request");
    add(empty,"p","Prepare a request, review the outgoing text, then choose Save to Lab. Or load three synthetic attempts and a pending proposal to explore the Lab.");
    add(empty,"a","Open the preparation workspace →").href="/platform"; return;
  }
  const bar=box(view,"bar");
  select(bar,"Frozen case revision",options(cases),cid,id=>{cid=id;left=right=null;render()});
  btn(bar,"Record an attempt",()=>manual());
  const c=get(cid), orig=c.payload.input;
  const info=box(view); add(info,"small","ORIGINAL CONTEXT   /   "+c.sha256.slice(0,12));
  add(info,"h3",orig.text||"Attachment only"); add(info,"p",c.payload.criteria.join(" • "));
  detail(info,"Exact input · "+orig.attachments.length+" attached files",orig);
  const rows=data.attempts.filter(r=>r.case_id===cid);
  if(!rows.length) {add(view,"p","No attempts on this revision yet. Record an existing result above.");return;}
  if(!rows.some(r=>r.id===left)) left=rows[0].id;
  if(!rows.some(r=>r.id===right)||right===left) right=rows.find(r=>r.id!==left)?.id;
  const grid=box(view,"grid");
  for(const [side,id] of [["A",left],["B",right]]) {
    const card=add(grid,"article");
    if(!id){add(card,"h3","Add a second result");add(card,"p","Compare against this same case and its attachments.");btn(card,"Record result",manual);continue;}
    const row=rows.find(r=>r.id===id), p=row.payload, preset=get(row.preset_id);
    const obs=data.observations.filter(o=>o.attempt_id===id);
    const correction=obs.filter(o=>o.payload.definition==="correction_seconds.v1"&&o.payload.unit==="s").at(-1);
    add(card,"small",side+"   /   "+p.identity.source);
    select(card,"Attempt",rows.map(r=>[r.id,name(r)]),id,v=>{
      if(side==="A"){if(v===right) right=left;left=v;}else{if(v===left)left=right;right=v;}render();
    });
    add(card,"h2",p.identity.model);
    add(card,"div",p.outcome+" · "+label(preset),p.failure?"bad":"ok");
    const metrics=box(card,"metrics");
    for(const [title,value] of [["Input tokens",p.usage?.prompt_eval_count ?? p.usage?.input_tokens],["Output tokens",p.usage?.eval_count ?? p.usage?.output_tokens],
        ["Correction · s",correction?correction.payload.value:p.timing.correction_seconds]]) {
      add(add(metrics,"div",title),"b",known(value));
    }
    if(correction) add(card,"p","Correction shows the latest stopwatch observation. Earlier values remain in measurements.");
    add(card,"p","Wall time (s) · "+known(p.timing.wall_seconds)+"   /   "+stamp(row));
    if(p.failure) add(card,"p",p.failure,"bad");
    add(card,"pre",p.response??"No response recorded");
    detail(card,"Outgoing context · "+new TextEncoder().encode(p.outgoing).length+" bytes",p.outgoing||"No outgoing text",true);
    detail(card,"Identity, preset & measurements",{attempt:row,preset,observations:obs});
    const note=detail(card,"Time a correction");
    add(note,"p","Time your review and edits below. Only elapsed seconds and notes are saved. The original attempt stays intact.");
    field(note,"Scratch copy",p.outgoing,"area");
    const notes=field(note,"Notes"); let start;
    const timer=btn(note,"Start stopwatch",async()=>{
      if(start===undefined){start=performance.now();timer.textContent="Stop & save time";return;}
      await write({action:"measure",id,seconds:Math.round(performance.now()-start)/1000,notes:notes.value});
    });
    if(p.response && p.identity.model!=="Original only"){
      const propose=detail(card,"Transcribe a model proposal");
      add(propose,"p","Enter only a suggestion from this model. It will remain pending for owner review.");
      const payload=field(propose,"Proposed preset JSON",json(preset.payload),"area"), reason=field(propose,"Model rationale");
      btn(propose,"Queue for review",()=>write({action:"propose",id,payload:JSON.parse(payload.value),reason:reason.value}));
    }
  }
}
function number(el) {
  if(el.validity.badInput || (el.value!=="" && Number(el.value)<0)) throw Error("Use nonnegative measurements.");
  return el.value===""?null:Number(el.value);
}
function manual() {
  if(!presets.length){go("library");$("status").textContent="Create a preset first.";return;}
  view.replaceChildren();
  const form=box(view), frozen=cid, attemptKey=key();
  add(form,"h2","Record an existing attempt");
  add(form,"p","Owner transcript · No model will run. Leave unknown measurements blank.");
  detail(form,"Frozen case",get(frozen).payload,true);
  const preset=select(form,"Preset revision",options(presets)),model=field(form,"Model / version");
  const outcome=select(form,"Outcome",["completed","failed","refused","timed_out","cancelled","unavailable"].map(v=>[v,v]));
  const response=field(form,"Response or partial output","","area"),outgoing=field(form,"Actual outgoing context","","area"),failure=field(form,"Failure reason (required for incomplete attempts)");
  const measures=box(form,"grid");
  const values=["Input tokens","Output tokens","Correction seconds","Wall seconds"].map(t=>field(measures,t,"","number"));
  btn(form,"Save to Lab",()=>{
    const [prompt,completion,correction,seconds]=values.map(number);
    if([prompt,completion].some(n=>n!==null&&!Number.isSafeInteger(n))) throw Error("Use whole token counts.");
    return write({action:"attempt",key:attemptKey,case:frozen,preset:preset.value,model:model.value,outcome:outcome.value,
      response:response.value,outgoing:outgoing.value,failure:failure.value,prompt,completion,correction,seconds});
  },"primary");
  btn(form,"Cancel",render);
}
function library() {
  add(view,"p","Each save creates an immutable revision. Presets document settings and never apply them automatically.");
  const grid=box(view,"grid");
  for(const [kind,rows] of [["case",cases],["preset",presets]]) {
    const card=add(grid,"article"); add(card,"h2",kind==="case"?"Cases":"Presets");
    const edit=box(card,"editor");
    function editor(id) {
      edit.replaceChildren(); const r=get(id), p=r?.payload;
      const chooser=select(edit,"Revision",[["","New "+kind],...options(rows)],id,editor);
      if(r) detail(edit,"Provenance",r);
      let payload;
      if(kind==="case"){
        const text=field(edit,"Original request",p?.input.text,"area"),criteria=field(edit,"Success criteria · one per line",p?.criteria.join("\n"),"area");
        if(p?.input.attachments.length) detail(edit,"Preserved files",p.input.attachments);
        payload=()=>({input:{text:text.value,attachments:p?.input.attachments||[]},criteria:criteria.value.split("\n").filter(Boolean),split:"development"});
        if(r) btn(edit,"Compare attempts",()=>{cid=id;go("compare")});
      } else {
        const design=field(edit,"Design",p?.design), settings=field(edit,"Settings JSON",json(p?.settings||{}),"area"),notes=field(edit,"Notes",p?.notes,"area");
        payload=()=>({design:design.value,settings:JSON.parse(settings.value),notes:notes.value});
      }
      if(r&&rows.find(x=>x.family===r.family)!==r) add(edit,"p","Historical version. Select the latest revision to edit.");
      else btn(edit,r?"Save next revision":"Create "+kind,()=>write({action:"revision",kind,parent:chooser.value,payload:payload()}),"primary");
    }
    editor(rows[0]?.id||"");
  }
}
async function receipt() {
  if(!confirm("Download all development records, including original files and outgoing context, as plaintext JSON? Keep it private.")) return;
  const raw=snapshot, hash=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(raw));
  const digest=Array.from(new Uint8Array(hash),b=>b.toString(16).padStart(2,"0")).join("");
  const a=document.createElement("a"); a.href=URL.createObjectURL(new Blob([raw],{type:"application/json"}));
  a.download="Lab-"+digest+".json"; a.click(); setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
function timeline() {
  const bar=box(view,"bar"); add(bar,"h2","Experiment history"); btn(bar,"Download private receipt",receipt);
  add(view,"p","Newest first · The receipt includes all visible revisions, attempts, observations and decisions.");
  for(const r of [...data.attempts].reverse()){
    const card=box(view),row=box(card,"bar");
    add(row,"small",stamp(r)+" · "+r.payload.identity.source);btn(row,"Inspect",()=>focusAttempt(r));
    add(card,"h3",name(r));add(card,"p",label(get(r.case_id))+" / "+label(get(r.preset_id)));
    detail(card,"Attempt receipt",r);
  }
}
function review() {
  add(view,"h2","Owner review");add(view,"p","Acceptance creates a candidate revision only. It never changes a running model or applies settings.");
  if(!pending.length) add(view,"p","No proposals await review.");
  for(const r of [...pending,...data.contributions.filter(r=>!pending.includes(r))]){
    const card=box(view), decision=data.decisions.find(d=>d.contribution_id===r.id);
    add(card,"small",(decision?.decision||"PENDING")+" · "+r.origin.name);
    add(card,"h3",r.payload.rationale);
    const grid=box(card,"grid");detail(grid,"Current target · "+r.target_id.slice(0,6),get(r.target_id).payload,true);
    detail(grid,"Proposed revision",r.payload.proposed_payload,true);
    for(const id of r.payload.cited_attempt_ids) {
      const row=data.attempts.find(a=>a.id===id);detail(card,"Evidence · "+name(row),row);
    }
    if(decision){detail(card,"Decision receipt",decision,true);continue;}
    const reason=field(card,"Owner reason (required)");
    for(const action of ["accept","reject"]) btn(card,action==="accept"?"Accept as candidate":"Reject",()=>{
      if(!reason.value.trim()) throw Error("Enter a review reason first.");
      if(confirm("Record permanent owner decision — "+action+"?")) return write({action:"review",confirmed:true,id:r.id,decision:action,reason:reason.value});
    });
  }
}
document.querySelectorAll("nav button").forEach(b=>b.onclick=()=>guard(async()=>{tab=b.dataset.tab;await refresh()}));
$("demo").onclick=()=>guard(()=>{if(confirm("Save a synthetic case, preset, three attempts and a pending proposal to this local library?")) return write({action:"demo"})});
guard(async()=>{token=(await (await fetch("/api/text/state")).json()).csrf_token;await refresh()});

function benchmarks() {
  const link=add(view,"a","Open Engine Lab ↗");
  link.href="/engines";
  add(view,"p","Only saved synthetic benchmarks appear here. Your teaching cases remain separate.");
  const panel=box(view);
  panel.textContent="Reading saved runs…";
  fetch("/api/engines/history", {method:"POST",headers:{"Content-Type":"application/json","X-SB-CSRF":token},body:"{}"})
    .then(async res=>{
      if(!res.ok) throw Error("Start the workbench with --engine-lab and check the private state directory.");
      const snapshot=await res.json();
      benchmarkChart(panel,snapshot.runs,snapshot.advice||[]);
    }).catch(error=>{panel.textContent=error.message;});
}
