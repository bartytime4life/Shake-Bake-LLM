"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path");
const html=fs.readFileSync(path.join(__dirname,"Shake_Bake_Room_Slice0.html"),"utf8");
const core=html.match(/<script>([\s\S]*?)<\/script>/)[1];
// Evaluate the known, committed fixture core, never imported dialogue.
const R=new Function(core+"\nreturn Room;")();
let passed=0;
function t(name,fn){fn();console.log("PASS",name);passed++}
function draft(){const s=R.create();R.prepare(s,"A");return s}
function awaiting(){const s=draft();R.approve(s);R.copied(s);return s}
function turn(s,role="A"){R.prepare(s,role);R.approve(s);R.copied(s);R.paste(s,s.draft.id+":"+s.draft.revision,R.fixture.scripts[role],"SCRIPTED_FIXTURE");R.accept(s)}
t("original intent and source versions preserved",()=>{let s=draft();assert.equal(s.intent,R.fixture.intent);assert.match(s.draft.message,/R4@1/);assert.match(s.draft.message,/S1@1 \(derived from R1\)/)});
t("handoff before explicit approval denied",()=>assert.throws(()=>R.copied(draft())));
t("edit invalidates approval",()=>{let s=draft();R.approve(s);let v=s.draft.revision;R.edit(s,"Please cite the records.");assert.equal(s.receipt,null);assert.ok(s.draft.revision>v);assert.throws(()=>R.copied(s))});
t("approval binds exact message",()=>{let s=draft();R.approve(s);s.draft.message+=" changed";assert.throws(()=>R.copied(s))});
t("invalid speaker denied",()=>assert.throws(()=>R.prepare(R.create(),"unknown")));
t("stale token denied",()=>assert.throws(()=>R.paste(awaiting(),"9:9","reply","MANUAL_UNVERIFIED")));
t("empty reply denied",()=>{let s=awaiting();assert.throws(()=>R.paste(s,"1:1"," ","MANUAL_UNVERIFIED"))});
t("pause blocks new handoff",()=>{let s=draft();R.pause(s);assert.throws(()=>R.approve(s));R.resume(s);R.approve(s)});
t("pause blocks arriving reply",()=>{let s=awaiting();R.pause(s);assert.throws(()=>R.paste(s,"1:1","late","MANUAL_UNVERIFIED"));R.resume(s);assert.equal(s.phase,"AWAITING")});
t("cancel blocks stale result",()=>{let s=awaiting();R.cancel(s);assert.throws(()=>R.paste(s,"1:1","late","MANUAL_UNVERIFIED"));assert.throws(()=>R.accept(s));assert.equal(s.turns.length,0)});
t("import remains exact and unverified",()=>{let s=awaiting(),raw="<b>literal text</b>\nline 2";R.paste(s,"1:1",raw,"MANUAL_UNVERIFIED");R.accept(s);assert.equal(s.turns[0].reply,raw);assert.equal(s.turns[0].origin,"MANUAL_UNVERIFIED")});
t("reject staged reply",()=>{let s=awaiting();R.paste(s,"1:1","reply","MANUAL_UNVERIFIED");R.reject(s);assert.equal(s.pending,null);assert.equal(s.turns.length,0);assert.equal(s.phase,"AWAITING")});
t("three-turn bound and ancestry",()=>{let s=R.create();turn(s);turn(s,"B");turn(s);assert.equal(s.phase,"LIMIT");assert.deepEqual(s.turns.map(x=>x.previous),[null,1,2]);assert.throws(()=>R.prepare(s,"A"))});
t("manual finish preserves admitted turns",()=>{let s=R.create();turn(s);R.finish(s);assert.equal(s.phase,"FINISHED");assert.equal(s.turns.length,1)});
t("unknown not false",()=>{let x=R.score({reviewed:5,missing:4,disputed:3,approval:"NO"},["R1@1","R4@1"]);assert.equal(x.correct,3);assert.equal(x.disposition,"REVIEW_MISMATCH")});
t("derived recap not independent",()=>{let x=R.score(R.fixture.expected,["R1@1","S1@1","R1@1"]);assert.deepEqual(x.independent,["R1"])});
t("wrong edition marked HOLD",()=>assert.equal(R.score(R.fixture.expected,["R1@2"]).disposition,"HOLD_INVALID_REFERENCE"));
t("missing answer remains missing",()=>{let x=R.score({reviewed:5},[]);assert.equal(x.correct,1);assert.equal(x.results[3].provided,null)});
t("exact receipt roundtrip",()=>{let s=R.create();turn(s);turn(s,"B");R.finish(s);let v=JSON.parse(R.exportReceipt(s));assert.deepEqual(v.state,s);assert.equal(v.fixture.intent,s.intent)});
console.log(passed+" synthetic mechanics tests passed.");
