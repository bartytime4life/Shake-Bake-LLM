"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),vm=require("node:vm"),path=require("node:path");
const html=fs.readFileSync(path.join(__dirname,"Shake_Bake_Room_Slice0.html"),"utf8");
class El{constructor(){this.hidden=false;this.value="";this.textContent="";this.children=[];this.handlers={}} addEventListener(k,f){this.handlers[k]=f} append(...x){this.children.push(...x)} replaceChildren(){this.children=[]} focus(){} select(){}}
const ids=new Map([...html.matchAll(/\bid="([^"]+)"/g)].map(m=>[m[1],new El()]));
ids.get("role").value="A";ids.get("approval").value="";
const d={getElementById:id=>{assert.ok(ids.has(id),id);return ids.get(id)},createElement:()=>new El()};
const ctx=vm.createContext({document:d});
for(const m of html.matchAll(/<script>([\s\S]*?)<\/script>/g))vm.runInContext(m[1],ctx);
const e=id=>ids.get(id),click=id=>e(id).handlers.click(),set=(id,v)=>e(id).value=v;
click("make");click("approve");set("revise","Cite sources.");click("revise-btn");assert.match(e("phase").textContent,/REVIEW/);assert.equal(e("copied").hidden,true);
click("approve");click("copied");click("pause");assert.equal(e("incoming").hidden,true);click("resume");set("reply-token","1:1");click("script");click("stage");assert.match(e("error").textContent,/Stale/);
set("reply-token","1:2");click("stage");click("accept");assert.match(e("log").children[0].children[1].textContent,/UNESTABLISHED/);
set("role","B");click("make");click("approve");click("copied");click("script");click("stage");click("accept");assert.match(e("log").children[1].children[1].textContent,/approval: NO/);
set("reviewed","5");set("missing","4");set("disputed","3");set("approval","NO");set("refs","R1@1,S1@1,R4@1");click("score");const x=JSON.parse(e("score-result").textContent);assert.equal(x.correct,3);assert.deepEqual(x.independent,["R1","R4"]);
click("finish");click("export");const r=JSON.parse(e("receipt").value);assert.equal(r.state.phase,"FINISHED");assert.equal(r.state.turns.length,2);
assert.match(html,/connect-src 'none'/);assert.doesNotMatch(html,/<script[^>]+src=|<link[^>]+href=/i);
console.log("PASS mock DOM: two complete scripted turns, approval revision, stale reply, pause/resume, typed scoring, transcript and local JSON receipt. Static CSP check passed. Not a real browser test.");
