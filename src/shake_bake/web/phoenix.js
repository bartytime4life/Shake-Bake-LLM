"use strict";
// This optional renderer has no access to request text, microphone or transport.
globalThis.ShakeBakePhoenix = () => {
  const $ = id => document.getElementById(id);
  const scene = $("phoenix-scene"), art = $("phoenix-art"), canvas = $("phoenix-effects");
  const label = $("phoenix-state"), toggle = $("phoenix-animate"), note = $("phoenix-motion-note");
  if (!scene || !label || !toggle) return {sync() {}, copied() {}, invalidate() {}};
  let ctx = null;
  try { ctx = canvas?.getContext("2d", {alpha: true}); } catch { /* Static artwork remains usable. */ }
  const media = globalThis.matchMedia?.("(prefers-reduced-motion: reduce)");
  const clock = () => globalThis.performance?.now() ?? Date.now();
  let listening = false, preparing = false, phase = "ready", copiedTimer = null;
  let frame = null, timer = null, generation = 0, exited = false;
  let width = 0, height = 0, dpr = 1, frames = 0, drawMs = 0, lastDrawAt = -Infinity;
  const available = !!ctx && !!globalThis.requestAnimationFrame && !!globalThis.cancelAnimationFrame;
  const embers = Array.from({length: 18}, (_, index) => ({
    x: .14 + ((index * 37) % 68) / 100,
    y: .42 + ((index * 19) % 50) / 100,
    speed: .018 + (index % 5) * .005, radius: .6 + (index % 3) * .4,
    offset: index * .137
  }));
  function motionReason() {
    if (!available) return "unavailable";
    if (exited) return "exited";
    if (document.hidden) return "hidden";
    if (media?.matches) return "reduced";
    if (!toggle.checked) return "off";
    if (!width || !height) return "waiting";
    return "on";
  }
  function clear() { if (ctx) ctx.clearRect(0, 0, canvas.width, canvas.height); }
  function stop() {
    generation++;
    if (frame !== null) cancelAnimationFrame(frame);
    if (timer !== null) clearTimeout(timer);
    frame = timer = null;
    clear();
  }
  function resize() {
    if (!available || !art || !canvas) return;
    const measured = art.getBoundingClientRect().width;
    width = Math.max(0, Math.min(960, Number.isFinite(measured) ? measured : 0));
    height = width * 778 / 2022;
    dpr = Math.min(1.5, Math.max(1, globalThis.devicePixelRatio || 1));
    canvas.width = Math.max(1, Math.floor(width * dpr));
    canvas.height = Math.max(1, Math.floor(height * dpr));
    scene.dataset.phoenixWidth = String(canvas.width);
    scene.dataset.phoenixHeight = String(canvas.height);
    scene.dataset.phoenixDpr = String(dpr);
  }
  function draw(timestamp) {
    const start = clock(), seconds = timestamp / 1000;
    clear();
    ctx.save(); ctx.scale(dpr, dpr);
    const energy = phase === "ready" ? .055 : phase === "copied" ? .12 : .09;
    // Two small glows sit on the fire already present in the unchanged image.
    for (const [x, y, radius] of [[.66, .6, .13], [.45, .76, .1]]) {
      const glow = ctx.createRadialGradient(width * x, height * y, 0, width * x, height * y, width * radius);
      glow.addColorStop(0, `rgba(255,164,48,${energy * (1 + .15 * Math.sin(seconds * 1.4))})`);
      glow.addColorStop(1, "rgba(248,72,22,0)");
      ctx.fillStyle = glow; ctx.fillRect(width * (x - radius), height * y - width * radius, width * radius * 2, width * radius * 2);
    }
    for (const ember of embers) {
      const life = (seconds * ember.speed + ember.offset) % 1;
      const alpha = Math.sin(life * Math.PI) * (phase === "ready" ? .25 : .45);
      ctx.fillStyle = `rgba(255,${Math.round(139 + life * 67)},70,${alpha})`;
      ctx.beginPath();
      ctx.arc(width * (ember.x + .015 * Math.sin(seconds * .6 + ember.offset)), height * (ember.y - life * .3), ember.radius, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
    const elapsed = Math.max(0, clock() - start);
    frames++; drawMs += elapsed;
    scene.dataset.phoenixFrames = String(frames);
    scene.dataset.phoenixDrawMs = drawMs.toFixed(3);
    scene.dataset.phoenixLastDrawMs = elapsed.toFixed(3);
  }
  function queue(delay = 0) {
    const owned = generation;
    const request = () => {
      timer = null;
      if (owned !== generation || motionReason() !== "on") return;
      frame = requestAnimationFrame(timestamp => {
        frame = null;
        if (owned !== generation || motionReason() !== "on") return;
        const wait = 1000 / (phase === "ready" ? 5 : phase === "copied" ? 8 : 12) - (timestamp - lastDrawAt);
        if (wait > .01) { queue(wait); return; }
        try { draw(timestamp); }
        catch { ctx = null; updateMotion(); return; }
        lastDrawAt = timestamp;
        // No catch-up bursts: one draw, then a full frame interval before rAF.
        queue(1000 / (phase === "ready" ? 5 : phase === "copied" ? 8 : 12));
      });
    };
    if (delay) timer = setTimeout(request, delay);
    else request();
  }
  function updateMotion() {
    stop();
    const reason = !ctx ? "unavailable" : motionReason();
    scene.dataset.phoenixMotion = reason;
    toggle.disabled = reason === "unavailable" || reason === "reduced" || reason === "exited";
    note.textContent = {
      on: "Animation affects this tab only.", off: "Animation off. The original artwork stays visible.",
      reduced: "Static artwork follows your reduced motion setting.", hidden: "Animation paused while this tab is hidden.",
      exited: "Animation paused after leaving this page.", waiting: "Animation waits for the artwork layout.",
      unavailable: "Static artwork. Animation is unavailable in this browser."
    }[reason];
    if (reason === "on") queue();
  }
  function cancelCopied() { if (copiedTimer !== null) clearTimeout(copiedTimer); copiedTimer = null; }
  function setPhase(next) {
    if (phase === next) return;
    phase = next; scene.dataset.phoenixState = phase;
    label.textContent = {ready: "Ready", listening: "Listening", preparing: "Preparing locally", copied: "Copied · paste it yourself"}[phase];
    updateMotion();
  }
  function current() { return listening ? "listening" : preparing ? "preparing" : "ready"; }
  toggle.addEventListener("change", updateMotion);
  document.addEventListener("visibilitychange", () => { if (document.hidden) { cancelCopied(); setPhase(current()); } updateMotion(); });
  media?.addEventListener?.("change", updateMotion);
  globalThis.addEventListener("resize", () => { resize(); updateMotion(); });
  globalThis.addEventListener("pagehide", () => { exited = true; cancelCopied(); setPhase(current()); updateMotion(); });
  globalThis.addEventListener("pageshow", event => { if (event.persisted && exited) { exited = false; updateMotion(); } });
  scene.dataset.phoenixState = "ready"; label.textContent = "Ready";
  scene.dataset.phoenixFrames = "0"; scene.dataset.phoenixDrawMs = "0.000";
  scene.dataset.phoenixLastDrawMs = "0.000";
  resize(); updateMotion();
  return {
    sync(state) {
      listening = state.listening === true; preparing = state.preparing === true;
      if (listening || preparing) { cancelCopied(); setPhase(current()); }
      else if (phase !== "copied") setPhase("ready");
    },
    invalidate() { cancelCopied(); setPhase(current()); },
    copied() {
      if (listening || preparing || exited || document.hidden) return;
      cancelCopied(); setPhase("copied");
      copiedTimer = setTimeout(() => { copiedTimer = null; setPhase(current()); }, 3500);
    }
  };
};
