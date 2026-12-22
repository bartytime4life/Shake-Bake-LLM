"use strict";
// Synthetic renderer events and a virtual frame clock; no browser or microphone.
const assert = require("node:assert/strict"), fs = require("node:fs"), path = require("node:path"), vm = require("node:vm");
const assets = process.argv[2] || path.join(__dirname, "../src/shake_bake/web");
const source = fs.readFileSync(path.join(assets, "phoenix.js"), "utf8");
class Element {
  constructor() {this.dataset = {}; this.listeners = {}; this.checked = true; this.disabled = false; this.textContent = "";}
  addEventListener(type, fn) {(this.listeners[type] ||= []).push(fn);}
  fire(type) {for (const fn of this.listeners[type] || []) fn();}
}
function harness(options = {}) {
  const nodes = Object.fromEntries(["phoenix-scene", "phoenix-art", "phoenix-effects", "phoenix-state", "phoenix-animate", "phoenix-motion-note"].map(id => [id, new Element()]));
  const timers = new Map(), rafs = new Map(), docEvents = {}, globalEvents = {}, mediaEvents = {};
  const h = {nodes, timers, rafs, time: 0, clears: 0, arcs: 0, fills: 0, draws: [], tick: 0};
  let next = 0;
  const ctx = {clearRect() {h.clears++;}, save() {}, restore() {}, scale() {}, beginPath() {},
    arc() {h.arcs++;}, fill() {h.fills++;}, fillRect() {}, createRadialGradient() {return {addColorStop() {}};}};
  nodes["phoenix-effects"].getContext = () => options.noCanvas ? null : ctx;
  nodes["phoenix-art"].getBoundingClientRect = () => ({width: options.width ?? 960});
  const document = {hidden: false, getElementById: id => options.missingElement === id ? null : nodes[id], addEventListener: (type, fn) => {docEvents[type] = fn;}};
  const media = {matches: options.reduced || false, addEventListener: (type, fn) => {mediaEvents[type] = fn;}};
  const context = {document, devicePixelRatio: options.dpr ?? 1,
    matchMedia: query => {assert.equal(query, "(prefers-reduced-motion: reduce)"); return media;},
    performance: {now: () => h.time + ((h.tick++ % 2) * .125)},
    setTimeout: (fn, ms) => {timers.set(++next, {fn, at: h.time + ms, ms}); return next;}, clearTimeout: id => timers.delete(id),
    requestAnimationFrame: fn => {rafs.set(++next, {fn, at: (Math.floor(h.time / (1000 / 60) + .0001) + 1) * (1000 / 60)}); return next;},
    cancelAnimationFrame: id => rafs.delete(id), addEventListener: (type, fn) => {globalEvents[type] = fn;}};
  vm.runInNewContext(source, context); h.renderer = context.ShakeBakePhoenix();
  h.data = nodes["phoenix-scene"].dataset;
  h.label = () => nodes["phoenix-state"].textContent;
  h.advance = ms => {
    const target = h.time + ms; let iterations = 0;
    while (true) {
      const events = [...timers].map(([id, event]) => ({id, event, type: "timer"})).concat([...rafs].map(([id, event]) => ({id, event, type: "raf"})));
      const soon = events.sort((a, b) => a.event.at - b.event.at)[0];
      if (!soon || soon.event.at > target + .0001) break;
      assert(iterations++ < 10000, "scheduler must remain bounded"); h.time = soon.event.at;
      (soon.type === "raf" ? rafs : timers).delete(soon.id);
      const before = Number(h.data.phoenixFrames || 0);
      soon.event.fn(h.time);
      if (Number(h.data.phoenixFrames || 0) > before) h.draws.push(h.time);
    }
    h.time = target;
  };
  h.off = () => {nodes["phoenix-animate"].checked = false; nodes["phoenix-animate"].fire("change");};
  h.on = () => {nodes["phoenix-animate"].checked = true; nodes["phoenix-animate"].fire("change");};
  h.hide = () => {document.hidden = true; docEvents.visibilitychange();};
  h.show = () => {document.hidden = false; docEvents.visibilitychange();};
  h.reduce = value => {media.matches = value; mediaEvents.change();};
  h.leave = () => globalEvents.pagehide();
  h.return = () => globalEvents.pageshow({persisted: true});
  h.queued = () => timers.size + rafs.size;
  return h;
}
function main() {
  let passed = 0;
  function check(name, run) {run(); passed++; console.log("PASS " + name);}
  check("state labels follow actual activity and copied is short, explicit handoff feedback", () => {
    const h = harness(); assert.equal(h.data.phoenixState, "ready"); assert.equal(h.label(), "Ready");
    h.renderer.sync({listening: true, preparing: false}); assert.equal(h.label(), "Listening");
    h.renderer.copied(); assert.equal(h.label(), "Listening");
    h.renderer.sync({listening: false, preparing: true}); assert.equal(h.label(), "Preparing locally");
    h.renderer.sync({listening: false, preparing: false}); assert.equal(h.label(), "Ready");
    h.renderer.copied(); assert.equal(h.label(), "Copied · paste it yourself");
    h.advance(3500); assert.equal(h.label(), "Ready");
    h.renderer.copied(); h.renderer.invalidate(); assert.equal(h.label(), "Ready");
    assert(!h.label().includes("Sent"));
  });
  check("reduced motion stops every draw schedule while retaining usable semantic feedback", () => {
    const h = harness({reduced: true}); assert.equal(h.queued(), 0); assert.equal(h.data.phoenixMotion, "reduced");
    assert(h.nodes["phoenix-animate"].disabled);
    h.renderer.sync({listening: false, preparing: true}); assert.equal(h.label(), "Preparing locally"); assert.equal(h.queued(), 0);
    h.renderer.sync({listening: false, preparing: false}); h.renderer.copied();
    assert.equal(h.label(), "Copied · paste it yourself"); assert.equal(h.timers.size, 1); assert.equal(h.rafs.size, 0);
    h.advance(3500); assert.equal(h.label(), "Ready"); assert.equal(h.queued(), 0); assert.equal(h.data.phoenixFrames, "0");
    h.reduce(false); h.advance(300); assert(Number(h.data.phoenixFrames) > 0);
    h.reduce(true); assert.equal(h.queued(), 0); assert.equal(h.data.phoenixMotion, "reduced");
  });
  check("manual off cancels pending rAF and timers, including stale callback ownership", () => {
    const h = harness(); const old = [...h.rafs.values()][0].fn;
    h.off(); assert.equal(h.queued(), 0); const clears = h.clears;
    old(100); assert.equal(h.queued(), 0); assert.equal(h.data.phoenixFrames, "0");
    h.advance(1000); assert.equal(h.clears, clears);
    h.on(); h.advance(250); assert(Number(h.data.phoenixFrames) > 0); assert(h.timers.size);
    h.off(); assert.equal(h.queued(), 0); assert.equal(h.data.phoenixMotion, "off");
    h.renderer.copied(); h.advance(3500); assert.equal(h.label(), "Ready"); assert.equal(h.queued(), 0);
  });
  check("hidden and exited pages clear effects, feedback timers and never revive stale copied state", () => {
    const h = harness(); h.advance(100); h.renderer.copied(); h.hide();
    assert.equal(h.queued(), 0); assert.equal(h.data.phoenixMotion, "hidden"); assert.equal(h.label(), "Ready");
    const count = h.data.phoenixFrames; h.advance(10000); assert.equal(h.data.phoenixFrames, count);
    h.show(); h.advance(250); assert.equal(h.label(), "Ready"); assert(Number(h.data.phoenixFrames) > Number(count));
    h.renderer.copied(); h.leave(); assert.equal(h.queued(), 0); assert.equal(h.label(), "Ready");
    h.show(); h.on(); h.advance(1000); assert.equal(h.queued(), 0); assert.equal(h.data.phoenixMotion, "exited");
    h.return(); h.advance(250); assert.equal(h.data.phoenixMotion, "on"); assert.equal(h.label(), "Ready");
  });
  check("frame rate, ember count and backing buffer stay bounded under normal and rapidly changing states", () => {
    const h = harness({width: 2400, dpr: 4}); h.renderer.sync({preparing: true}); h.advance(10000);
    const frames = Number(h.data.phoenixFrames); assert(frames >= 90 && frames <= 121, String(frames));
    assert.equal(h.arcs, frames * 18); assert.equal(h.data.phoenixDpr, "1.5");
    assert.equal(Number(h.data.phoenixWidth), 1440); assert(Number(h.data.phoenixHeight) <= 555);
    assert(Number(h.data.phoenixDrawMs) >= 0); assert(Number(h.data.phoenixLastDrawMs) >= 0);
    for (let i = 0; i < 100; i++) {h.renderer.sync({listening: i % 2 === 0, preparing: i % 2 !== 0}); h.advance(10);}
    for (let index = 1; index < h.draws.length; index++) assert(h.draws[index] - h.draws[index - 1] >= 1000 / 12 - .02);
  });
  check("idle draws at most five frames per second and exposes read-only measurement attributes", () => {
    const h = harness(); h.advance(10000); const frames = Number(h.data.phoenixFrames);
    assert(frames >= 40 && frames <= 51, String(frames)); assert.equal(h.arcs, frames * 18);
    assert.equal(Number(h.data.phoenixWidth), 960); assert(Number(h.data.phoenixHeight) <= 370);
    assert.equal(h.nodes["phoenix-motion-note"].textContent, "Animation affects this tab only.");
  });
  check("missing or failed canvas leaves the original art and all labels usable without draw schedules", () => {
    for (const options of [{noCanvas: true}, {missingElement: "phoenix-effects"}]) {
      const h = harness(options); assert.equal(h.queued(), 0); assert.equal(h.data.phoenixMotion, "unavailable");
      h.renderer.sync({listening: true}); assert.equal(h.label(), "Listening"); assert.equal(h.queued(), 0);
      h.renderer.sync({}); h.renderer.copied(); assert.equal(h.label(), "Copied · paste it yourself");
      h.advance(3500); assert.equal(h.label(), "Ready"); assert.equal(h.data.phoenixFrames, "0");
    }
    const h = harness({missingElement: "phoenix-scene"}); h.renderer.sync({}); h.renderer.copied(); h.renderer.invalidate(); assert.equal(h.queued(), 0);
  });
  console.log(`${passed} phoenix event/render checks passed; synthetic timing is not browser or inference performance qualification.`);
}
try {main();} catch (error) {console.error(error); process.exitCode = 1;}
