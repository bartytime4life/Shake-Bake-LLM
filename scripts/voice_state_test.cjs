"use strict";
// Synthetic event/transport and PCM checks. No browser, microphone or speech model.
const assert = require("node:assert/strict"), fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const {randomUUID} = require("node:crypto");
const assets = process.argv[2] || path.join(__dirname, "../src/shake_bake/web");
const source = fs.readFileSync(path.join(assets, "voice.js"), "utf8");
const page = fs.readFileSync(path.join(assets, "platform.html"), "utf8");
const deferred = () => {let resolve, reject; const promise = new Promise((a, b) => {resolve = a; reject = b;}); return {promise, resolve, reject};};
const flush = async () => {for (let i = 0; i < 25; i++) await Promise.resolve();};
class Element {
  constructor() {this.value = ""; this.textContent = ""; this.disabled = false; this.hidden = false; this.listeners = {};}
  addEventListener(type, fn) {(this.listeners[type] ||= []).push(fn);}
  async fire(type) {for (const fn of this.listeners[type] || []) await fn();}
}
async function harness() {
  const nodes = Object.fromEntries([...page.matchAll(/id="([^"]+)"/g)].map(match => [match[1], new Element()]));
  const timers = new Map(), docEvents = {}, globalEvents = {}, calls = [], contexts = [], audioNodes = [];
  let counter = 0;
  const h = {nodes, timers, calls, contexts, audioNodes, text: "Typed original", appended: [], reads: [], phases: [], taskID: "1".repeat(32),
    state: {backend: {model: "ggml-synthetic.bin"}, local_ai_enabled: true, recent: []},
    result: {state: "DONE", audio_discarded: true, transcript: " Keep 3 examples.\n", receipt: {interpretation: "unverified"}}};
  const track = {stopped: false, stop() {this.stopped = true;}, addEventListener() {}};
  h.track = track; h.stream = {getTracks: () => [track]};
  class AudioContext {
    constructor() {this.sampleRate = h.sampleRate || 16000; this.state = "running"; this.audioWorklet = {addModule: async url => {assert.equal(url, "/voice-worklet.js");}}; contexts.push(this);}
    resume() {return Promise.resolve();}
    close() {this.state = "closed"; return Promise.resolve();}
    createMediaStreamSource() {return {connect() {}, disconnect() {}};}
  }
  class AudioWorkletNode {
    constructor(context, name, options) {
      assert.equal(name, "shake-bake-recorder"); assert.equal(options.channelCount, 1);
      this.port = {postMessage: text => {assert.equal(text, "stop"); Promise.resolve().then(() => this.port.onmessage?.({data: {type: "done", reason: "stopped"}}));}, close() {}};
      audioNodes.push(this);
    }
    connect() {} disconnect() {}
  }
  const document = {hidden: false, getElementById: id => {assert(nodes[id], id); return nodes[id];}, addEventListener: (type, fn) => {docEvents[type] = fn;}};
  h.document = document;
  const context = {document, navigator: {mediaDevices: {getUserMedia: async constraints => {h.micCalls = (h.micCalls || 0) + 1; assert.equal(constraints.video, false); return h.permission ? h.permission.promise : h.stream;}}},
    isSecureContext: true, AudioContext, AudioWorkletNode, TextEncoder, TextDecoder, Uint8Array,
    setTimeout: (fn, ms) => {timers.set(++counter, {fn, ms}); return counter;}, clearTimeout: id => timers.delete(id),
    addEventListener: (type, fn) => {globalEvents[type] = fn;}, crypto: {randomUUID},
    btoa: text => Buffer.from(text, "binary").toString("base64")};
  vm.runInNewContext(source, context);
  h.voice = context.ShakeBakeVoice({
    api: async (url, body) => {
      calls.push({url, body: body ? JSON.parse(JSON.stringify(body)) : null});
      if (url === "/api/voice/state") return h.state;
      if (url.endsWith("/discard")) {if (h.discardError) throw new Error("workbench_unavailable"); return {state: "DISCARDED", audio_discarded: true};}
      if (url === "/api/voice/tasks") {if (h.startError) throw h.startError; return {task_id: h.taskID, state: "RUNNING"};}
      assert.match(url, /^\/api\/voice\/tasks\/[a-f0-9]{32}$/);
      return h.reads.length ? h.reads.shift().promise : h.result;
    },
    setBusy: active => {h.busy = active;}, clearHistory: () => {h.cleared = true;},
    setState: phase => h.phases.push(phase),
    appendTranscript: text => {if (h.tooLarge) return false; h.appended.push(text); h.text += "\n\n" + text; return true;}
  });
  h.voice.sync({connected: true, enabled: true, preparing: false}); await flush();
  h.emit = data => audioNodes.at(-1).port.onmessage?.({data});
  h.record = async () => {await nodes["voice-record"].fire("click"); await flush(); h.emit({type: "pcm", buffer: new Uint8Array(32000).buffer});};
  h.stop = async () => {await nodes["voice-stop"].fire("click"); await flush();};
  h.transcribe = async () => {await nodes["voice-transcribe"].fire("click"); await flush();};
  h.hide = () => {document.hidden = true; docEvents.visibilitychange();};
  h.leave = () => globalEvents.pagehide();
  return h;
}
async function main() {
  let passed = 0;
  async function check(name, run) {await run(); console.log("PASS " + name); passed++;}
  await check("no capture at load; Stop, transcription, correction and append are explicit", async () => {
    const h = await harness(); assert.equal(h.micCalls, undefined); assert.equal(h.nodes["voice-record"].disabled, false);
    assert.deepEqual(h.phases, ["ready"]);
    await h.record(); assert(h.busy); assert.equal(h.phases.at(-1), "listening");
    await h.stop(); assert(h.track.stopped); assert.equal(h.contexts[0].state, "closed"); assert.equal(h.busy, false); assert.equal(h.phases.at(-1), "ready");
    assert.equal(h.calls.filter(call => call.url === "/api/voice/tasks").length, 0);
    await h.transcribe(); assert.equal(h.text, "Typed original"); assert.equal(h.nodes["voice-raw"].textContent, " Keep 3 examples.\n");
    assert(h.phases.includes("preparing")); assert.equal(h.phases.at(-1), "ready");
    h.text = "Newer typed original"; h.nodes["voice-corrected"].value = "Keep exactly 3 examples; offline.";
    await h.nodes["voice-corrected"].fire("input"); await h.nodes["voice-add"].fire("click");
    assert.equal(h.text, "Newer typed original\n\nKeep exactly 3 examples; offline.");
    assert.equal(h.voice.history()[0].raw_transcript, " Keep 3 examples.\n");
    assert.equal(h.voice.history()[0].corrected_transcript, "Keep exactly 3 examples; offline.");
    await h.nodes["voice-add"].fire("click"); assert.equal(h.appended.length, 1);
    assert(h.calls.every(call => call.url.startsWith("/api/voice/")));
  });
  await check("cancelled pending permission releases a later granted stream", async () => {
    const h = await harness(); h.permission = deferred(); const waiting = h.nodes["voice-record"].fire("click"); await flush();
    assert.equal(h.micCalls, 1); assert.deepEqual(h.phases, ["ready"]); await h.nodes["voice-discard"].fire("click");
    h.permission.resolve(h.stream); await waiting;
    assert(h.track.stopped); assert.equal(h.contexts[0].state, "closed"); assert.equal(h.audioNodes.length, 0); assert.equal(h.busy, false);
  });
  await check("hidden tab and page exit stop capture without transcription", async () => {
    for (const action of ["hide", "leave"]) {
      const h = await harness(); await h.record(); h[action]();
      assert(h.track.stopped); assert.equal(h.contexts[0].state, "closed"); assert.equal(h.busy, false);
      assert.equal(h.calls.filter(call => call.url === "/api/voice/tasks").length, 0); assert(h.nodes["voice-transcribe"].hidden);
    }
  });
  await check("denied permission and unsupported sample rate retain typed text", async () => {
    const h = await harness(); h.permission = deferred(); const waiting = h.nodes["voice-record"].fire("click"); await flush();
    const error = new Error("denied"); error.name = "NotAllowedError"; h.permission.reject(error); await waiting;
    assert.equal(h.busy, false); assert.equal(h.text, "Typed original"); assert.match(h.nodes["voice-status"].textContent, /denied/);
    h.permission = null; h.sampleRate = 48000; await h.nodes["voice-record"].fire("click");
    assert.equal(h.micCalls, 1); assert.equal(h.contexts.at(-1).state, "closed");
  });
  await check("lost start acknowledgement reconciles without another audio upload", async () => {
    const h = await harness(); await h.record(); await h.stop(); h.startError = new Error("connection lost"); await h.transcribe();
    assert(h.busy); assert(!h.nodes["voice-check"].hidden); const start = h.calls.find(call => call.url === "/api/voice/tasks");
    assert.equal(Buffer.from(start.body.audio.pcm_base64, "base64").length, 32000);
    h.state.recent = [{task_id: h.taskID, request_id: start.body.request_id}]; await h.nodes["voice-check"].fire("click");
    assert.equal(h.busy, false); assert.equal(h.calls.filter(call => call.url === "/api/voice/tasks").length, 1);
    assert.equal(h.nodes["voice-raw"].textContent, " Keep 3 examples.\n");
  });
  await check("expired acknowledgement recovers with no retained audio or automatic retry", async () => {
    const h = await harness(); await h.record(); await h.stop(); h.startError = new Error("lost"); await h.transcribe();
    await h.nodes["voice-check"].fire("click"); assert.equal(h.busy, false); assert(h.nodes["voice-transcribe"].hidden);
    assert.equal(h.calls.filter(call => call.url === "/api/voice/tasks").length, 1); assert.match(h.nodes["voice-status"].textContent, /No retained/);
  });
  await check("discard wins a completed result and late poll cannot replace a newer transcript", async () => {
    const h = await harness(); await h.record(); await h.stop(); const oldRead = deferred(); h.reads.push(oldRead);
    const pending = h.nodes["voice-transcribe"].fire("click"); await flush();
    const start = h.calls.find(call => call.url === "/api/voice/tasks");
    h.state.recent = [{task_id: h.taskID, request_id: start.body.request_id}];
    h.result = {state: "DISCARDED", audio_discarded: true}; await h.nodes["voice-discard"].fire("click");
    assert.equal(h.busy, false); assert.equal(h.nodes["voice-review"].hidden, true);
    h.result = {state: "DONE", audio_discarded: true, transcript: "Newer transcript", receipt: {interpretation: "unverified"}};
    h.taskID = "2".repeat(32); await h.record(); await h.stop(); await h.transcribe();
    oldRead.resolve({state: "DONE", audio_discarded: true, transcript: "Old late transcript", receipt: {interpretation: "unverified"}}); await pending;
    assert.equal(h.nodes["voice-raw"].textContent, "Newer transcript"); assert.equal(h.text, "Typed original");
  });
  await check("pause releases recording and held PCM; preparing disables microphone and append", async () => {
    const h = await harness(); await h.record(); h.voice.sync({connected: true, enabled: false, preparing: false});
    assert(h.track.stopped); assert.equal(h.busy, false); assert(h.nodes["voice-transcribe"].hidden);
    h.voice.sync({connected: true, enabled: true, preparing: true}); assert(h.nodes["voice-record"].disabled);
    h.voice.sync({connected: true, enabled: true, preparing: false}); await h.record(); await h.stop();
    h.voice.sync({connected: true, enabled: false, preparing: false}); assert(h.nodes["voice-transcribe"].hidden);
  });
  await check("a pause in another workbench is noticed during capture", async () => {
    const h = await harness(); await h.record(); h.state.local_ai_enabled = false;
    const guard = [...h.timers.values()].find(timer => timer.ms === 2000); assert(guard); await guard.fn(); await flush();
    assert(h.track.stopped); assert.equal(h.busy, false); assert(h.nodes["voice-transcribe"].hidden);
    assert.match(h.nodes["voice-status"].textContent, /paused/);
    assert.equal(h.calls.filter(call => call.url === "/api/voice/tasks").length, 0);
  });
  await check("missing backend and failed output offer recovery without replacing prior transcript", async () => {
    const h = await harness(); h.state.backend = null; await h.nodes["voice-refresh"].fire("click"); assert(h.nodes["voice-record"].disabled);
    assert.match(h.nodes["voice-status"].textContent, /setup/); h.state.backend = {model: "synthetic"}; await h.nodes["voice-refresh"].fire("click");
    await h.record(); await h.stop(); await h.transcribe();
    h.result = {state: "ERROR", code: "speech_timeout", audio_discarded: true}; await h.record(); await h.stop(); await h.transcribe();
    assert.equal(h.nodes["voice-raw"].textContent, " Keep 3 examples.\n"); assert.match(h.nodes["voice-status"].textContent, /three-minute/);
  });
  await check("oversize append refuses without clipping; discard clears transcript metadata", async () => {
    const h = await harness(); await h.record(); await h.stop(); await h.transcribe(); h.tooLarge = true;
    await h.nodes["voice-add"].fire("click"); assert.equal(h.text, "Typed original"); assert.equal(h.voice.history().length, 0);
    h.tooLarge = false; await h.nodes["voice-add"].fire("click"); const text = h.text;
    await h.nodes["voice-discard"].fire("click"); assert.equal(h.voice.history().length, 0); assert(h.cleared);
    assert.equal(h.text, text); assert.equal(h.nodes["voice-raw"].textContent, ""); assert.equal(h.nodes["voice-corrected"].value, "");
  });
  await check("AudioWorklet emits bounded little-endian mono PCM and stops at 120 seconds", async () => {
    let Recorder; const messages = [];
    class Processor {constructor() {this.port = {postMessage: data => messages.push(data)};}}
    vm.runInNewContext(fs.readFileSync(path.join(assets, "voice-worklet.js"), "utf8"), {
      AudioWorkletProcessor: Processor, sampleRate: 16000, registerProcessor: (name, cls) => {assert.equal(name, "shake-bake-recorder"); Recorder = cls;}});
    const run = new Recorder(); run.process([[new Float32Array([-1, 0, 1, Number.NaN])]]); run.port.onmessage({data: "stop"});
    const data = messages.find(message => message.type === "pcm").buffer;
    const view = new DataView(data); assert.deepEqual([0,2,4,6].map(offset => view.getInt16(offset, true)), [-32768,0,32767,0]);
    messages.length = 0; const full = new Recorder();
    for (let index = 0; index < 15001; index++) full.process([[new Float32Array(128)]]);
    assert.equal(messages.filter(message => message.type === "pcm").reduce((n, message) => n + message.buffer.byteLength, 0), 16000*2*120);
    assert.equal(messages.filter(message => message.type === "done").length, 1); assert.equal(messages.at(-1).reason, "limit");
  });
  console.log(`${passed} voice event/PCM checks passed; no microphone or recognition quality qualification.`);
}
main().catch(error => {console.error(error); process.exitCode = 1;});
