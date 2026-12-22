"use strict";
const byId = id => document.getElementById(id);
const cards = new Map(), runs = new Map();
let token, enabled = false, busy = false;
async function api(path = "", body) {
  const res = await fetch("/api/engines"+path, body ? {
    method:"POST", headers:{"Content-Type":"application/json","X-SB-CSRF":token},
    body:JSON.stringify(body)
  } : {});
  const data = await res.json();
  if (!res.ok) throw Error(data.error || "Reconnect to Shake & Bake");
  return data;
}
function controls() {
  for (const c of cards.values()) {
    c.scan.disabled = c.select.disabled = busy || !enabled;
    c.run.disabled = busy || !enabled || !c.select.value;
  }
}
function median(rows, key) {
  const a = rows.filter(r=>["pass","mismatch"].includes(r.status))
    .map(r=>r[key]).filter(Number.isFinite).sort((a,b)=>a-b);
  if (!a.length) return "—";
  return ((a[Math.floor(a.length/2)]+a[Math.floor((a.length-1)/2)])/2).toFixed(1);
}
function show(c, record) {
  const rows = record?.rows || [];
  const correct = rows.filter(r=>r.status==="pass").length;
  c.progress.value = correct;
  c.metrics.replaceChildren();
  for (const [label,value] of [["Exact",record ? correct+" / "+rows.length : "—"],
    ["Median ms",median(rows,"ms")],["End-to-end tok/s",median(rows,"rate")]]) {
    const span=document.createElement("span"), b=document.createElement("b");
    b.textContent=value;
    span.append(b,label);
    c.metrics.append(span);
  }
  if (!record) return;
  c.message.textContent = record.model+" · "+(record.error || (record.running ?
    "Running "+rows.length+"/12" : "Finished · "+rows.length+" attempts"));
  if (record.running || runs.has(record.started)) return;
  runs.set(record.started,record);
  byId("save").disabled=false;
  const box=document.createElement("details"), title=document.createElement("summary");
  title.textContent=[record.engine,record.model,record.started,record.error || correct+"/12 exact"].join(" · ");
  const table=document.createElement("table");
  const add = values => {
    const row=table.insertRow();
    for (const value of values) row.insertCell().textContent=value ?? "—";
  };
  add(["Task","Result","ms","Tokens","tok/s"]);
  for (const r of rows) add([r.case+" "+r.repeat,r.status,r.ms,r.tokens,r.rate]);
  box.append(title,table);
  byId("history").prepend(box);
}
async function refresh() {
  try {
    const data=await api();
    token=data.csrf_token;
    enabled=data.enabled;
    busy=Boolean(data.last?.running);
    byId("status").textContent=enabled ? (busy ? "Benchmark running. Keep this page open." :
      "Ready · Find models on a trusted local server to begin.") :
      "Paused · Launch with --engine-lab and enable local AI in the workbench.";
    if (data.last) show(cards.get(data.last.engine),data.last);
    if (busy) setTimeout(refresh,650);
  } catch {
    enabled=false;
    byId("status").textContent="Connection lost. Reload after restarting the workbench.";
  }
  controls();
}
for (const engine of ["Betelgeuse","Ollama"]) {
  const node=byId("card").content.firstElementChild.cloneNode(true);
  const c={};
  for (const key of ["scan","run","message","metrics","select","progress"])
    c[key]=node.querySelector(["select","progress"].includes(key)?key:"."+key);
  cards.set(engine,c);
  node.querySelector("small").textContent=engine==="Ollama"?"02 / LOCAL CHAT":"01 / LOCAL COMPLETIONS";
  node.querySelector("h2").textContent=engine;
  c.select.setAttribute("aria-label",engine+" model");
  c.message.textContent="No measurements yet";
  c.scan.onclick=async()=>{
    busy=true; controls(); c.select.replaceChildren();
    try {
      const {models}=await api("/models",{engine});
      for (const model of models) c.select.add(new Option(model,model));
      c.message.textContent=models.length?"Check selection before running.":"No eligible models.";
    } catch {c.message.textContent="Discovery failed. Check local server and settings.";}
    busy=false; controls();
  };
  c.run.onclick=async()=>{
    busy=true; controls();
    try {await api("/run",{engine,model:c.select.value});}
    catch (err) {c.message.textContent=err.message;}
    await refresh();
  };
  byId("cards").append(node);
  show(c);
}
byId("save").onclick=()=>{
  const blob=new Blob([JSON.stringify([...runs.values()],null,2)],{type:"application/json"});
  const a=document.createElement("a");
  a.href=URL.createObjectURL(blob); a.download="engine-lab.json"; a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
controls();
refresh();
