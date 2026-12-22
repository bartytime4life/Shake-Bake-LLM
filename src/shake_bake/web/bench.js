"use strict";
// One chart renderer for saved and in-session synthetic receipts.
function benchmarkChart(root, records, advice=[]) {
  const prev = Array.from(root.querySelectorAll("select"), s=>s.value);
  root.replaceChildren();
  root.classList.add("bench");
  function el(parent, kind, text) {
    const item=document.createElement(kind);
    if (text!==undefined) item.textContent=text;
    parent.append(item);
    return item;
  }
  el(root,"h2","Performance history");
  if (!records.length) {
    el(root,"p","Run a benchmark or load saved runs to compare them here.");
    return;
  }
  const ordered=[...records].sort((a,b)=>b.started.localeCompare(a.started));
  const filters=el(root,"div");
  filters.className="bench-filters";
  function filter(name, choices, index) {
    const label=el(filters,"label",name);
    const select=el(label,"select");
    for (const [key,value] of choices) select.add(new Option(value,key));
    if (choices.some(([key])=>key===prev[index])) select.value=prev[index];
    select.onchange=draw;
    return select;
  }
  const steps = [...new Set(ordered.flatMap(r=>r.levels||[]))].sort((a,b)=>a-b);
  const sizes = steps.map(k=>[String(k),k+"K retrieval"]);
  if (ordered.some(r=>r.suite==="synthetic-v1")) sizes.unshift(["short","Four short tasks"]);
  const tasks=[["code","Code"],["troubleshoot","Troubleshooting"],["documents","Documents"],["search","Search"]];
  if (ordered.some(r=>r.suite==="workloads-v1")) sizes.unshift(...tasks);
  const scope=filter("Workload",sizes,0);
  const metric=filter("Measure",[["ms","Median latency · ms"],["rate","End-to-end tok/s"],
    ["accuracy","Exact answers · %"],["input_tokens","Reported input tokens"],
    ["vram","Peak GPU memory · MiB"],["ram","Peak host RAM · MiB"]],1);
  const engine=filter("Engine",[["all","Both"],["Betelgeuse","Betelgeuse"],["Ollama","Ollama"]],2);
  const report=el(root,"div");
  report.className="bench-report";
  const plot=el(root,"div");
  el(root,"p","Newest first. Timing uses completed replies. Accuracy uses all planned trials. Memory peaks cover the whole run. Compare weights and settings before interpreting differences.");
  function draw() {
    report.replaceChildren();
    const matching=advice.filter(a=>a.workload===scope.value && (engine.value==="all"||a.engine===engine.value));
    const best=matching.find(a=>a.recommended);
    el(report,"small","SAVED RUNS · TEST RECOMMENDATION");
    el(report,"h3",best?best.engine+" · "+best.model:"No recommendation for this selection");
    el(report,"p",best?"Three consecutive exact runs. Latest median "+best.ms+" ms. This suggestion does not approve access to source.":
       "Save three comparable, fully correct runs. Clear any regressions and select Both to see the overall recommendation.");
    for (const a of matching) {
      const line=el(report,"div");
      const state=a.flags.length?"Review · "+a.flags.join(" + "):a.stable?"Stable":a.count<3?"Building baseline":"Retest";
      const ident=a.digest?a.digest.slice(0,8):"alias only";
      const ms=a.ms===null?"unknown":a.ms+" ms";
      const baseline=a.baseline_ms===null?"": " vs "+a.baseline_ms+" ms baseline";
      el(line,"b",state+" · "+a.engine+" · "+a.model+" · "+ident);
      el(line,"div",a.count+" saved · "+(a.monitored?"monitored":"unmonitored")+" · "+
         a.exact+"/"+a.planned+" exact"+(a.baseline_exact===null?"":" vs "+a.baseline_exact+" baseline")+" · "+ms+baseline);
      if(a.flags.length) line.className="watch";
    }
    plot.replaceChildren();
    const series=[];
    for (const r of ordered) {
      if (engine.value!=="all" && r.engine!==engine.value) continue;
      const short=scope.value==="short";
      const task=tasks.some(([key])=>key===scope.value);
      if (task ? r.suite!=="workloads-v1" : short ? r.suite!=="synthetic-v1" : !r.levels?.includes(Number(scope.value))) continue;
      const planned=task?3:short?12:1;
      const rows=short?r.rows:r.rows.filter(row=>task?row.case===scope.value:row.size_k===Number(scope.value));
      const completed=rows.filter(row=>["pass","mismatch"].includes(row.status));
      const k=metric.value;
      const memory=k==="ram"||k==="vram";
      const values=(memory?(r.samples||[]):completed).map(row=>row[k]).filter(Number.isFinite).sort((a,b)=>a-b);
      const n=values.length;
      let value=n ? (memory?values[n-1]:(values[Math.floor(n/2)]+values[Math.floor((n-1)/2)])/2) : null;
      if (k==="accuracy") value=rows.length?100*rows.filter(x=>x.status==="pass").length/planned:null;
      series.push({r,value,note:rows.length?((short||task)?completed.length+"/"+planned+" completed":rows[0].status):"Not reached"});
    }
    const max=metric.value==="accuracy"?100:Math.max(1,...series.map(s=>s.value??0));
    if (!series.length) el(plot,"p","No matching runs.");
    for (const {r,value,note} of series) {
      const line=el(plot,"div");
      line.className="bench-row";
      const meta=el(line,"div");
      el(meta,"b",r.engine+" · "+r.model);
      el(meta,"div",new Date(r.started).toLocaleString()+" · "+note+(r.error?" · "+r.error:""));
      const text=value===null?"Unknown":String(Number(value.toFixed(2)));
      if (value!==null) {
        const bar=el(line,"progress");
        bar.setAttribute("aria-label",r.engine+" "+r.model+" "+metric.value+" "+text);
        bar.max=max; bar.value=value;
        bar.className=r.engine==="Ollama"?"oll":"bel";
      } else el(line,"span","—");
      el(line,"strong",text);
    }
  }
  draw();
}
