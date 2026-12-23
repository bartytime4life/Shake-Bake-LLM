"use strict";
const byId = id => document.getElementById(id);
const cards = new Map(), runs = new Map();
let advice=[], active, latest, token, enabled = false, busy = false;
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
  byId("tuning").disabled = busy || !enabled;
  byId("compare").disabled = !cards.get("Ollama").select.value;
  byId("monitor").disabled = busy;
  byId("suite").disabled = busy;
  byId("stop").disabled = !active;
  byId("archive").disabled = busy || !latest;
  byId("load").disabled = busy || !token;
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
function plot(samples) {
  const grid = document.createElement("div");
  if (!samples) return grid;
  grid.className = "traces";
  if (!samples.length) {
    grid.textContent = "No hardware samples captured";
    return grid;
  }
  for (const [key, label, unit] of [["ram","Host RAM","GiB"],["vram","GPU memory","GiB"],
    ["utilization","GPU load","%"],["temperature","GPU temp","°C"]]) {
    const panel = document.createElement("div");
    const values = samples.map(p=>p[key]).filter(Number.isFinite);
    const peak = Math.max(...values);
    const display = n => unit==="GiB" ? (n/1024).toFixed(2) : n;
    panel.textContent = label;
    const reading = document.createElement("b");
    const last = samples.at(-1)[key];
    reading.textContent = Number.isFinite(last) ? display(last)+" "+unit : "Unavailable";
    panel.append(reading);
    if (values.length) {
      const chart = document.createElementNS("http://www.w3.org/2000/svg","svg");
      chart.setAttribute("viewBox","0 0 160 44");
      chart.setAttribute("aria-hidden","true");
      const scale = key==="utilization" ? 100 : Math.max(1,peak);
      const trace = document.createElementNS(chart.namespaceURI,"path");
      let d="", connected=false;
      for (const point of samples) {
        if (!Number.isFinite(point[key])) {connected=false; continue;}
        const x = 2+155*(point.ms-samples[0].ms)/Math.max(1,samples.at(-1).ms-samples[0].ms);
        const y = 41-38*point[key]/scale;
        d += (connected?"L":"M")+x+" "+y+"h0.5";
        connected=true;
      }
      trace.setAttribute("d",d);
      chart.append(trace);
      panel.append(chart,"Peak "+display(peak)+" "+unit);
    }
    grid.append(panel);
  }
  const caption = document.createElement("small");
  caption.textContent = samples.length+" samples · "+(samples.at(-1).ms/1000).toFixed(1)+" s · system wide";
  grid.append(caption);
  return grid;
}
function comparison(record) {
  const panel = document.createElement("div");
  panel.className = "comparison";
  const {num_ctx, num_batch, think} = record.tuning;
  const heading = document.createElement("strong");
  heading.textContent = `Requested · ${num_ctx} context / ${num_batch} batch / thinking ${think}`;
  panel.append(heading);
  const table = document.createElement("table");
  const groups = ["default","candidate"].map(arm=>record.rows.filter(r=>r.arm===arm));
  const scores = groups.map(rows=>rows.filter(r=>r.status==="pass").length);
  function line(label, values) {
    const row = table.insertRow();
    for (const text of [label,...values]) {
      const cell = document.createElement(row.rowIndex===0 || !row.cells.length ? "th" : "td");
      cell.textContent = text;
      row.append(cell);
    }
  }
  line("Short tasks", ["Default","Candidate"]);
  line("Exact", scores.map(n=>n+"/12"));
  for (const [label,key] of [["Latency · ms","ms"],["Load · ms","load_ms"],
      ["Prefill · tok/s","prefill"],["Decode · tok/s","decode"],["End-to-end · tok/s","rate"]])
    line(label,groups.map(rows=>median(rows,key)));
  const note = document.createElement("p");
  note.textContent = record.running ? "Collecting results…" :
    record.error || groups.some(rows=>rows.length!==12) ? "Incomplete or invalid run. Repeat before comparing." :
    scores[1]<scores[0] ? "Accuracy dropped. Keep the baseline." :
    scores.some(n=>n<12) ? "Review failed tasks before choosing settings." :
    "Both passed all checks. Repeat to confirm latency differences.";
  panel.append(table,note);
  return panel;
}
function performanceHistory() {
  benchmarkChart(byId("trends"),[...runs.values()].filter(r=>!r.tuning),advice);
}
function show(c, record, historyOnly=false) {
  const rows = record?.rows || [];
  const total=record?.planned || 12;
  if(c) c.progress.max=total;
  const correct = rows.filter(r=>r.status==="pass").length;
  if (!historyOnly) {
    c.graphs.replaceChildren(plot(record?.samples));
    if (record?.tuning) c.graphs.prepend(comparison(record));
    c.progress.value = correct;
    c.metrics.replaceChildren();
    for (const [label,value] of [["Exact",record ? correct+" / "+total : "—"],
      ["Median ms",median(rows,"ms")],["End-to-end tok/s",median(rows,"rate")]]) {
      const span=document.createElement("span"), b=document.createElement("b");
      b.textContent=value;
      span.append(b,label);
      c.metrics.append(span);
    }
    if (!record) return;
    c.message.textContent = record.model+" · "+(record.error || (record.running ?
      "Running "+rows.length+"/"+total : "Finished · "+rows.length+" attempts"));
  }
  if (record.running || runs.has(record.sha256)) return;
  runs.set(record.sha256,record);
  byId("save").disabled=false;
  performanceHistory();
  const box=document.createElement("details"), title=document.createElement("summary");
  title.textContent=[record.engine,record.model,record.suite,record.started,record.error || correct+"/"+total+" exact"].join(" · ");
  const table=document.createElement("table");
  const add = values => {
    const row=table.insertRow();
    for (const value of values) row.insertCell().textContent=value ?? "—";
  };
  if (record.tuning) box.append(comparison(record));
  add(["Task","Result","ms","Input tokens","Output tokens","tok/s"]);
  for (const r of rows) add([r.arm ? r.arm+" · "+r.case+" "+r.repeat : r.size_k?r.case:r.case+" "+r.repeat,r.reason||r.status,r.ms,r.input_tokens,r.tokens,r.rate]);
  box.prepend(title);
  box.append(plot(record.samples),table);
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
    latest = data.last?.sha256;
    active=busy?data.last.started:null;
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
  for (const key of ["scan","run","message","metrics","graphs","select","progress"])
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
  const start=async settings=>{
    byId("notice").textContent="";
    busy=true; controls();
    try {await api("/run",{engine,model:c.select.value,...settings,monitor:byId("monitor").checked});}
    catch (err) {byId("notice").textContent=c.message.textContent=err.message; busy=false; controls(); return;}
    await refresh();
  };
  c.run.onclick=()=>start({workloads:byId("suite").value==="profiles",max_k:Number(byId("suite").value)||0});
  if (engine==="Ollama") {
    node.insertBefore(byId("tuner").content.cloneNode(true),c.message);
    c.select.onchange=controls;
  }
  byId("cards").append(node);
  if (engine==="Ollama") {
    const preset=byId("preset"), ctx=byId("ctx"), batch=byId("batch"), think=byId("think");
    preset.onchange=()=>{
      [ctx.value,batch.value]=preset.value.split(",");
      think.value="default";
    };
    ctx.onchange=batch.onchange=think.onchange=()=>{preset.value="custom";};
    byId("compare").onclick=()=>start({tuning:{
      num_ctx:Number(ctx.value),num_batch:Number(batch.value),think:think.value
    }});
  }
  show(c);
}
async function storage(save) {
  busy=true;
  controls();
  try {
    const notice=byId("notice");
    if (save) {
      const result=await api("/save",{sha256:latest});
      advice=result.advice||[];
      performanceHistory();
      notice.textContent="Saved · "+result.saved.slice(0,12);
    } else {
      const result=await api("/history",{});
      advice=result.advice||[];
      for (const record of result.runs.reverse()) show(null,record,true);
      performanceHistory();
      notice.textContent=result.runs.length+" stored runs checked";
    }
  } catch (err) {
    byId("notice").textContent="History unavailable · "+err.message;
  } finally {
    busy=false;
    controls();
  }
}
byId("archive").onclick=()=>storage(true);
byId("load").onclick=()=>storage(false);
byId("save").onclick=()=>{
  const blob=new Blob([JSON.stringify([...runs.values()],null,2)],{type:"application/json"});
  const a=document.createElement("a");
  a.href=URL.createObjectURL(blob); a.download="engine-lab.json"; a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};
byId("suite").onchange=()=>{
  const size=Number(byId("suite").value);
  byId("profiles").hidden=byId("suite").value!=="profiles";
  byId("stress").hidden=!size;
  for (const c of cards.values()) c.run.textContent=size?"Run through "+size+"K":"Run 12 trials";
};
byId("stop").onclick=async()=>{
  try {
    await api("/stop",{started:active});
    byId("notice").textContent="Stopping after the current request.";
  } catch {byId("notice").textContent="Run changed or already finished.";}
};
byId("suite").onchange();
benchmarkChart(byId("trends"),[]);
controls();
refresh();
