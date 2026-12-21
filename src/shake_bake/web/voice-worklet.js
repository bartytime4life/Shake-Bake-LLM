"use strict";
// Capture only; no recognition, network, playback, or persistent storage.
class ShakeBakeRecorder extends AudioWorkletProcessor {
  constructor() {
    super();
    this.frames = 0; this.used = 0; this.buffer = new ArrayBuffer(4096); this.done = false;
    this.port.onmessage = event => { if (event.data === "stop") this.finish("stopped"); };
  }
  flush() {
    if (!this.used) return;
    const buffer = this.buffer.slice(0, this.used * 2);
    this.port.postMessage({type: "pcm", buffer}, [buffer]); this.used = 0;
  }
  finish(reason) {
    if (this.done) return;
    this.flush(); this.done = true; this.port.postMessage({type: "done", reason});
  }
  process(inputs) {
    if (this.done) return false;
    if (sampleRate !== 16000) { this.finish("unsupported_rate"); return false; }
    const mono = inputs[0]?.[0];
    if (!mono) return true;
    const view = new DataView(this.buffer);
    for (const sample of mono) {
      if (this.frames >= 16000 * 120) { this.finish("limit"); return false; }
      const value = Number.isFinite(sample) ? Math.max(-1, Math.min(1, sample)) : 0;
      view.setInt16(this.used++ * 2, Math.round(value * (value < 0 ? 32768 : 32767)), true);
      this.frames++;
      if (this.used === 2048) this.flush();
    }
    if (this.frames === 16000 * 120) { this.finish("limit"); return false; }
    return true;
  }
}
registerProcessor("shake-bake-recorder", ShakeBakeRecorder);
