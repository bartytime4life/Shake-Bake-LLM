"use strict";
// Event-driven checks of the shipped script with deferred synthetic transport.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const {randomUUID} = require("node:crypto");
const root = path.join(__dirname, "../src/shake_bake/web");
const source = fs.readFileSync(process.argv[2] || path.join(root, "platform.js"), "utf8");
const page = fs.readFileSync(path.join(root, "platform.html"), "utf8");
const digest = "a".repeat(64), task = "1".repeat(32);
const deferred = () => { let resolve, reject; const promise = new Promise((yes, no) => {resolve = yes; reject = no;}); return {promise, resolve, reject}; };
const flush = async () => { for (let i = 0; i < 15; i++) await Promise.resolve(); };

class Element {
  constructor(id = "") { this.id = id; this.value = ""; this.textContent = ""; this.listeners = {}; this.children = []; this.files = []; this.checked = false; this.disabled = false; this.hidden = false; }
  set value(value) { this._value = this.id === "text-outgoing" ? String(value).replace(/\r\n?/g, "\n") : value; }
  get value() { return this._value; }
  addEventListener(name, callback) { (this.listeners[name] ||= []).push(callback); }
  async fire(name) { await Promise.all((this.listeners[name] || []).map(callback => callback({preventDefault() {}}))); }
  replaceChildren(...items) { this.children = items; }
  append(...items) { this.children.push(...items); }
  add(item) { this.children.push(item); }
  focus() { this.focused = true; }
  select() { this.selected = true; }
  click() {}
  remove() { this.removed = true; }
}

async function harness(withVoice = false, withPhoenix = false) {
  const nodes = Object.fromEntries([...page.matchAll(/id="([^"]+)"/g)].map(match => [match[1], new Element(match[1])]));
  nodes["text-review"].hidden = true;
  const requests = [], timers = new Map(); let nextTimer = 0;
  const state = {csrf_token: "test", local_ai_enabled: true, allow_candidate_trials: true, recent: []};
  const h = {nodes, requests, state, start: null, read: null, clipboard: null, cancel: null, voiceHistory: [], phoenixEvents: []};
  h.result = () => ({state: "DONE", outcome: "DRAFT", draft: "Synthetic complete outgoing context", model_draft: "Synthetic local draft", uncertainties: [],
    design: "platform_text_v3", handoff_schema: "platform_handoff_v1",
    // Deliberately reorder keys, as the real Python validator does.
    original_input: {attachments: h.start.input.attachments, text: h.start.input.text},
    model: "synthetic:latest", digest, interpretation: "unverified", usage: {}, elapsed_ms: 1});
  const fetch = async (url, options) => {
    const body = options.body ? JSON.parse(options.body) : null;
    requests.push({url, body}); let value, status = 200;
    if (url === "/api/text/state") value = state;
    else if (url === "/api/inventory") value = {models: [{name: "synthetic:latest", digest}]};
    else if (url === "/api/text/tasks") {
      h.start = body;
      if (h.startError) throw new Error("lost acknowledgement");
      if (h.refusal) { status = 400; value = {error: h.refusal}; }
      else value = {task_id: task, state: "RUNNING"};
    } else if (url.endsWith("/cancel")) value = h.cancel ? await h.cancel.promise : {state: "CANCELLED"};
    else if (url === `/api/text/tasks/${task}`) value = h.read ? await h.read.promise : h.result();
    else throw new Error("Unexpected fetch " + url);
    return {ok: status < 400, status, json: async () => value};
  };
  vm.runInNewContext(source, {document: {getElementById: id => {assert(nodes[id], `Missing element ${id}`); return nodes[id];}, createElement: () => new Element()},
    location: {protocol: "http:"}, TextEncoder, TextDecoder, AbortController, AbortSignal, crypto: {randomUUID},
    setTimeout: (callback, ms) => { const id = ++nextTimer; timers.set(id, {callback, ms}); return id; }, clearTimeout: id => timers.delete(id),
    Option: class extends Element { constructor(text, value) {super(); this.textContent = text; this.value = value;} },
    fetch, navigator: {clipboard: {writeText: text => {h.copied = text; return h.clipboard?.promise || Promise.resolve();}}},
    ShakeBakeVoice: withVoice ? callbacks => {h.voiceCallbacks = callbacks; return {sync: value => {h.voiceState = value;}, history: () => JSON.parse(JSON.stringify(h.voiceHistory))};} : undefined,
    ShakeBakePhoenix: withPhoenix ? () => ({sync: value => h.phoenixEvents.push({type: "sync", ...value}), invalidate: () => h.phoenixEvents.push({type: "invalidate"}), copied: () => h.phoenixEvents.push({type: "copied"})}) : undefined,
    Blob, URL: {createObjectURL: blob => {h.savedBlob = blob; return "blob:synthetic";}, revokeObjectURL() {}}, console});
  await flush();
  h.change = async value => {nodes["text-input"].value = value; await nodes["text-input"].fire("input");};
  h.ready = async () => {
    await h.change("  Exact request 世界\n");
    await nodes["text-refresh-models"].fire("click");
    nodes["text-model"].value = "synthetic:latest"; await nodes["text-model"].fire("change");
    nodes["text-trial-consent"].checked = true; await nodes["text-trial-consent"].fire("change");
    assert.equal(nodes["text-prepare"].disabled, false);
  };
  return h;
}

async function main() {
  let passed = 0;
  async function check(name, run) {await run(); passed++; console.log("PASS " + name);}
  const context = outgoing => JSON.parse(outgoing.match(/^(?:`{3,}|~{3,})json\n([\s\S]*?)\n(?:`{3,}|~{3,})$/m)[1]);
  await check("Python key order does not reject the matching exact original", async () => {
    const h = await harness(); await h.ready(); await h.nodes["text-form"].fire("submit");
    assert.match(h.nodes["text-status"].textContent, /Draft ready/);
    assert.equal(h.nodes["text-review"].hidden, false);
    assert.equal(h.nodes["text-original-view"].textContent, "  Exact request 世界\n");
    assert.equal(h.nodes["text-outgoing"].value, "Synthetic complete outgoing context");
    assert.equal(h.nodes["text-local-draft"].textContent, "Synthetic local draft");
    assert.equal(h.nodes["text-local-suggestion"].hidden, false);
    assert.match(h.nodes["text-measurements"].textContent, /input: unknown; output: unknown/);
    assert(h.requests.every(call => call.url.startsWith("/api/")));
    await h.nodes["text-use-original"].fire("click");
    assert.equal(h.nodes["text-local-suggestion"].hidden, true);
    assert.equal(h.nodes["text-local-draft"].textContent, "");
    assert.match(h.nodes["text-measurements"].textContent, /No local model draft is included/);
    assert.doesNotMatch(h.nodes["text-measurements"].textContent, /No model ran/);
  });
  await check("late result cannot replace edited input", async () => {
    const h = await harness(); await h.ready(); h.read = deferred();
    const preparing = h.nodes["text-form"].fire("submit"); await flush();
    await h.change("Newer input stays"); h.read.resolve(h.result()); await preparing;
    assert.equal(h.nodes["text-input"].value, "Newer input stays");
    assert.equal(h.nodes["text-review"].hidden, true);
    assert.match(h.nodes["text-status"].textContent, /newer words were kept/);
  });
  await check("lost acknowledgement is reconciled without another start", async () => {
    const h = await harness(); await h.ready(); h.startError = true;
    await h.nodes["text-form"].fire("submit");
    assert.match(h.nodes["text-status"].textContent, /uncertain/);
    h.state.recent = [{task_id: task, request_id: h.start.request_id}];
    await h.nodes["text-check"].fire("click");
    assert.match(h.nodes["text-status"].textContent, /Draft ready/);
    assert.equal(h.requests.filter(call => call.url === "/api/text/tasks").length, 1);
  });
  await check("definite refusal permits retry without losing input", async () => {
    const h = await harness(); await h.ready(); h.refusal = "helper_busy";
    await h.nodes["text-form"].fire("submit");
    assert.match(h.nodes["text-status"].textContent, /No task started/);
    assert.equal(h.nodes["text-prepare"].disabled, false);
    assert.equal(h.nodes["text-input"].value, "  Exact request 世界\n");
  });
  await check("an expired acknowledged task can be explicitly retried after checking service state", async () => {
    const h = await harness(); await h.ready(); h.read = deferred();
    const preparing = h.nodes["text-form"].fire("submit"); await flush();
    h.read.reject(new Error("unknown_or_expired_task")); await preparing;
    const originalId = h.start.request_id;
    await h.nodes["text-check"].fire("click");
    assert.equal(h.nodes["text-retry"].hidden, false);
    h.read = null; await h.nodes["text-retry"].fire("click");
    assert.equal(h.start.request_id, originalId);
    assert.match(h.nodes["text-status"].textContent, /Draft ready/);
    assert.equal(h.requests.filter(call => call.url === "/api/text/tasks").length, 2);
  });
  await check("cancellation wins a simultaneous completed response", async () => {
    const h = await harness(); await h.ready(); h.read = deferred(); h.cancel = deferred();
    const preparing = h.nodes["text-form"].fire("submit"); await flush();
    const cancelling = h.nodes["text-cancel"].fire("click");
    h.read.resolve(h.result()); await preparing;
    h.cancel.resolve({state: "DONE"}); await cancelling;
    assert.equal(h.nodes["text-review"].hidden, true);
    assert.match(h.nodes["text-status"].textContent, /No new draft was applied/);
  });
  await check("delayed clipboard success cannot claim newer text was copied", async () => {
    const h = await harness(false, true); await h.ready(); await h.nodes["text-original"].fire("click"); h.clipboard = deferred();
    const copying = h.nodes["text-copy"].fire("click");
    h.nodes["text-outgoing"].value = "Later outgoing edit"; await h.nodes["text-outgoing"].fire("input");
    h.clipboard.resolve(); await copying;
    assert.equal(context(h.copied).text, "  Exact request 世界\n");
    assert.match(h.nodes["text-copy-status"].textContent, /Outgoing text edited/);
    assert.equal(h.phoenixEvents.filter(event => event.type === "copied").length, 0);
    h.clipboard = null; await h.nodes["text-copy"].fire("click");
    assert.equal(h.phoenixEvents.at(-1).type, "copied");
    await h.nodes["text-select"].fire("click");
    assert.equal(h.phoenixEvents.at(-1).type, "invalidate");
    assert.equal(h.phoenixEvents.filter(event => event.type === "copied").length, 1);
    await h.change("Changed input revokes copied feedback");
    assert(h.phoenixEvents.slice(-2).some(event => event.type === "invalidate"));
  });
  await check("invalid UTF-8 keeps earlier exact attached text including BOM and CRLF", async () => {
    const h = await harness(); await h.ready();
    const good = new TextEncoder().encode("\ufeffExact\r\n");
    h.nodes["text-files"].files = [{name: "note.txt", size: good.length, arrayBuffer: async () => good.buffer}];
    await h.nodes["text-files"].fire("change");
    h.nodes["text-files"].files = [{name: "bad.txt", size: 1, arrayBuffer: async () => new Uint8Array([255]).buffer}];
    await h.nodes["text-files"].fire("change");
    assert.match(h.nodes["text-status"].textContent, /Files were not replaced/);
    await h.nodes["text-original"].fire("click"); await h.nodes["text-copy"].fire("click");
    assert.equal(context(h.copied).attachments[0].text, "\ufeffExact\r\n");
    assert(!h.copied.includes("\r"), "Line endings must be losslessly encoded before textarea normalization");
    await h.nodes["text-form"].fire("submit");
    assert.equal(h.start.input.attachments[0].text, "\ufeffExact\r\n");
    assert.equal(h.start.input.attachments[0].name, "note.txt");
  });
  await check("removing an old file during a pending selection does not leave preparation blocked", async () => {
    const h = await harness(); await h.ready();
    const good = new TextEncoder().encode("old");
    h.nodes["text-files"].files = [{name: "old.txt", size: 3, arrayBuffer: async () => good.buffer}];
    await h.nodes["text-files"].fire("change");
    const hold = deferred(); h.nodes["text-files"].files = [{name: "new.txt", size: 3, arrayBuffer: () => hold.promise}];
    const selecting = h.nodes["text-files"].fire("change");
    await h.nodes["text-attachments"].children[0].children[1].fire("click");
    hold.resolve(good.buffer); await selecting;
    assert.equal(h.nodes["text-prepare"].disabled, false);
    await h.nodes["text-form"].fire("submit");
    assert.deepEqual(h.start.input.attachments, []);
  });
  await check("voice append preserves typed text, rejects overflow and shares handoff busy state", async () => {
    const h = await harness(true, true); await h.ready();
    const before = h.nodes["text-input"].value;
    assert.equal(h.voiceCallbacks.appendTranscript("x".repeat(6000)), false);
    assert.equal(h.nodes["text-input"].value, before);
    assert.equal(h.voiceCallbacks.appendTranscript("Corrected voice words 世界"), true);
    assert.equal(h.nodes["text-input"].value, before + "\n\nCorrected voice words 世界");
    h.voiceCallbacks.setBusy(true); assert(h.nodes["text-original"].disabled); assert(h.nodes["text-prepare"].disabled);
    h.voiceCallbacks.setState("listening"); assert.equal(h.phoenixEvents.at(-1).listening, true);
    h.voiceCallbacks.setState("preparing"); assert.equal(h.phoenixEvents.at(-1).preparing, true);
    h.voiceCallbacks.setState("ready"); assert.equal(h.phoenixEvents.at(-1).preparing, false);
    h.voiceCallbacks.setBusy(false); assert.equal(h.nodes["text-prepare"].disabled, false);
  });
  await check("review v3 exports exact context, edit status and corrected voice history", async () => {
    const h = await harness(true); await h.ready();
    h.voiceHistory = [{raw_transcript: "Recognized 4", corrected_transcript: "Requested 3", receipt: {interpretation: "unverified"}}];
    await h.nodes["text-original"].fire("click"); await h.nodes["text-export"].fire("click");
    const result = JSON.parse(await h.savedBlob.text());
    assert.equal(result.schema, "platform_review_v3"); assert.deepEqual(result.voice_history, h.voiceHistory); assert.equal(result.provider_usage, null);
    assert.equal(result.context_status, "exact_original_only");
    const text = h.nodes["text-outgoing"].value; h.voiceHistory = []; h.voiceCallbacks.clearHistory();
    await h.nodes["text-export"].fire("click"); assert.deepEqual(JSON.parse(await h.savedBlob.text()).voice_history, []);
    assert.equal(h.nodes["text-outgoing"].value, text);
    h.nodes["text-outgoing"].value = "User removed context"; await h.nodes["text-outgoing"].fire("input");
    await h.nodes["text-export"].fire("click"); const edited = JSON.parse(await h.savedBlob.text());
    assert.equal(edited.context_status, "user_edited_not_verified"); assert.equal(edited.edited, true);
  });
  await check("older raw-only result is refused while original review remains available", async () => {
    const h = await harness(); await h.ready(); const result = h.result;
    h.result = () => ({...result(), design: "platform_text_v2"});
    await h.nodes["text-form"].fire("submit");
    assert.match(h.nodes["text-status"].textContent, /Unsupported handoff format/);
    assert(h.nodes["text-review"].hidden); assert(!h.nodes["text-original"].disabled);
    await h.nodes["text-original"].fire("click");
    assert.equal(context(h.nodes["text-outgoing"].value).text, h.nodes["text-input"].value);
  });
  console.log(`${passed} Platform event/transport checks passed; no browser or real model qualification.`);
}
main().catch(error => {console.error(error); process.exitCode = 1;});
