// Exercise shipped scripts against the real HTTP service with a minimal DOM, without rendering.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict");
const url=process.argv[2];
assert(/^http:\/\/127\.0\.0\.1:\d+$/.test(url));
class Element {
  constructor(tag){this.tag=tag;this.children=[];this.textContent="";this.value="";this.classList={toggle(){}};}
  add(o){if(!this.children.length)this.value=o.value;this.append(o)}
  append(...items){this.children.push(...items)}
  setAttribute(){}
  addEventListener(k,f){this["on"+k]=f}
  replaceChildren(...items){this.children=items}
  all(){return [this,...this.children.flatMap(c=>c.all())]}
}
async function load(id) {
  const page=await fetch(url+"/"+id);
  const cookie=page.headers.get("set-cookie").split(";")[0];
  const html=await page.text();
  const ids=Object.fromEntries([...html.matchAll(/ id="([^"]+)"/g)].map(m=>[m[1],new Element(m[1])]));
  const tabs=[...html.matchAll(/data-tab="([^"]+)"/g)].map(m=>Object.assign(new Element("button"),{dataset:{tab:m[1]}}));
  let dropAck = id==="platform";
  const ctx={document:{getElementById:k=>ids[k],querySelectorAll:()=>tabs,createElement:k=>new Element(k)},
    window:{scrollTo(){}},location:new URL(url),TextEncoder,crypto:require("node:crypto").webcrypto,
    Option:class extends Element{constructor(t,v){super("option");this.textContent=t;this.value=v}},
    setTimeout,clearTimeout,AbortController,performance,confirm:()=>true,prompt:()=>"Keep Friday",
    fetch:async(path,opt={})=>{
      assert(["/api/lab","/api/text/state"].includes(path));
      const response=await fetch(url+path,{...opt,headers:{...opt.headers,Cookie:cookie,Origin:url}});
      if(dropAck && path==="/api/lab" && response.ok){
        await response.text(); dropAck=false; throw Error("Synthetic lost acknowledgement");
      }
      return response;
    }};
  vm.runInNewContext(fs.readFileSync("src/shake_bake/web/"+id+".js","utf8"),ctx);
  for(let i=0;i<300;i++){
    if(ids.view?.children.length||ids["text-connection"]?.textContent==="Connected locally")return {ids,tabs};
    await new Promise(r=>setTimeout(r,20));
  }
  throw Error(ids.status?.textContent||"Connection failure");
}
(async()=>{
  const p=(await load("platform")).ids;
  p["text-input"].value="Friday <i>test</i>";p["text-input"].oninput();p["text-original"].onclick();
  p["text-outgoing"].value="edited handoff";p["text-outgoing"].oninput();
  await p["lab-save"].onclick();
  assert.match(p["lab-status"].textContent,/Synthetic lost acknowledgement/);
  await p["lab-save"].onclick();
  assert.match(p["lab-status"].textContent,/Saved locally/);
  await p["lab-save"].onclick();
  const {ids,tabs}=await load("lab");
  const nodes=()=>ids.view.all(), find=t=>nodes().find(n=>n.textContent===t);
  assert(find("edited handoff"));
  await ids.demo.onclick();
  assert(find("Ember")&&find("Cinder"));
  const b=nodes().filter(n=>n.tag==="select").at(-1); b.value=b.children[2].value;b.onchange();
  assert(find("Ash")&&find("Unknown"));
  await find("Start stopwatch").onclick();
  await find("Stop & save time").onclick();
  assert(nodes().some(n=>String(n.textContent).includes("latest stopwatch")));
  await tabs[3].onclick();
  nodes().find(n=>n.tag==="input").value="synthetic evidence";
  await find("Accept as candidate").onclick();
  assert(find("Decision receipt"));
  await tabs[1].onclick();assert(find("Save next revision"));
  const fields=nodes().filter(n=>n.tag==="textarea");
  fields[1].value="Preserve Friday and 17 pumps";
  await find("Save next revision").onclick();
  assert(find("Preserve Friday and 17 pumps"));
  await tabs[2].onclick();assert.equal(nodes().filter(n=>n.textContent==="Inspect").length,4);
  console.log("PASS lost acknowledgement, duplicate save, comparison, timeout, stopwatch, owner acceptance, new revision and history");
})().catch(e=>{console.error(e);process.exitCode=1});
