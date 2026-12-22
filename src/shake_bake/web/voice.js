"use strict";
globalThis.ShakeBakeVoice = ({api, setBusy, appendTranscript, clearHistory, setState = () => {}}) => {
  const $ = id => document.getElementById(id), maximum = 16000 * 2 * 120;
  const message = text => { $("voice-status").textContent = text; };
  const explain = code => ({speech_backend_not_configured: "Configure a local speech backend using the setup instructions",
    speech_backend_changed: "The configured speech executable or weights changed; restart with the intended local files",
    speech_timeout: "Local transcription reached its three-minute limit",
    speech_failed: "The local speech backend failed; check the executable and GGML model",
    speech_invalid_transcript: "The local backend did not return usable text",
    speech_cancelled: "Transcription was discarded",
    local_ai_disabled: "Enable Local AI for this service before recording or transcribing",
    helper_busy: "Another transcription, preparation or source check is active",
    voice_duration_limit: "Record between a quarter second and two minutes",
    NotAllowedError: "Microphone access was denied; allow it for this local page in your browser, then try again",
    NotFoundError: "No microphone is available; connect one and retry, or keep typing",
    NotReadableError: "The microphone is unavailable or in use; check your input device",
    unsupported_audio: "This browser cannot capture local 16 kHz audio; use a current browser on the local app address"}[code] || code);
  let connected = false, enabled = false, preparing = false, backend = null, refreshGeneration = 0;
  let capture = null, pcm = null, task = null, transcript = null, history = [], handles = new Set();
  let refreshBusy = false, lastBusy = false, lastState = null;
  const supported = () => globalThis.isSecureContext && !!navigator.mediaDevices?.getUserMedia && !!globalThis.AudioContext && !!globalThis.AudioWorkletNode;
  function controls() {
    const active = !!capture || !!task;
    const phase = capture?.phase === "recording" ? "listening" : task ? "preparing" : "ready";
    $("voice-record").disabled = active || preparing || !connected || !enabled || !backend || !supported() || !!pcm;
    $("voice-stop").hidden = !capture || capture.phase !== "recording";
    $("voice-transcribe").hidden = !pcm;
    $("voice-transcribe").disabled = active || preparing || !connected || !enabled || !backend;
    $("voice-discard").hidden = !active && !pcm && !transcript && !history.length && !handles.size;
    $("voice-check").hidden = !task || !task.uncertain;
    $("voice-refresh").disabled = active || refreshBusy;
    $("voice-add").disabled = !transcript || transcript.applied || active || preparing || !$("voice-corrected").value.trim();
    $("voice-corrected").disabled = active || preparing || !!transcript?.applied;
    if (lastBusy !== active) { lastBusy = active; setBusy(active); }
    if (lastState !== phase) { lastState = phase; setState(phase); }
  }
  async function refresh() {
    const generation = ++refreshGeneration; refreshBusy = true; controls();
    try {
      const state = await api("/api/voice/state");
      if (generation !== refreshGeneration) return;
      backend = state.backend; enabled = enabled && state.local_ai_enabled;
      $("voice-backend").textContent = backend ? `Local ${backend.model} · English · CPU · unqualified` : "Local speech is not configured. Typing is ready.";
      if (!supported()) message("Local microphone capture is unavailable in this browser. Keep typing or open this app in a current browser.");
      else if (!backend) message("Follow Local speech setup below, then restart the app and refresh. Nothing is downloaded automatically.");
    } catch { backend = null; $("voice-backend").textContent = "Speech readiness unavailable. Retry after reconnecting."; }
    finally { if (generation === refreshGeneration) { refreshBusy = false; controls(); } }
  }
  function release(run) {
    clearTimeout(run.timer); clearTimeout(run.permissionTimer); clearTimeout(run.guardTimer);
    run.stream?.getTracks().forEach(track => track.stop());
    run.node?.disconnect(); run.source?.disconnect();
    if (run.node) { run.node.port.onmessage = null; run.node.port.close(); }
    if (run.context && run.context.state !== "closed") run.context.close().catch(() => {});
    if (!capture || capture === run) $("voice-timer").textContent = "Microphone off";
  }
  function discardCapture(reason) {
    const run = capture;
    if (run) { capture = null; run.cancelled = true; run.chunks = []; release(run); }
    pcm = null; if (reason) message(reason); controls();
  }
  function finishCapture(run, reason) {
    if (capture !== run) return;
    release(run); capture = null;
    if (reason === "unsupported_rate" || run.count < 8000) { pcm = null; message("No recording kept. Record at least a quarter second with a supported 16 kHz audio context."); }
    else {
      pcm = new Uint8Array(run.count); let offset = 0;
      for (const chunk of run.chunks) { pcm.set(chunk, offset); offset += chunk.length; }
      message(`Recording stopped${reason === "limit" ? " at the two-minute limit" : ""}. ${(pcm.length / 32000).toFixed(1)} seconds in this tab. Transcribe locally or discard.`);
    }
    run.chunks = []; controls();
  }
  function stopCapture() {
    const run = capture;
    if (!run || run.phase !== "recording") return;
    run.phase = "stopping"; run.stream.getTracks().forEach(track => track.stop());
    clearTimeout(run.timer); run.node.port.postMessage("stop");
    run.timer = setTimeout(() => { if (capture === run) discardCapture("Recorder did not confirm Stop. Microphone released and recording discarded; typed text is kept."); }, 1000);
    message("Microphone stopped. Finishing the local recording…"); controls();
  }
  async function checkCapturePermission(run) {
    if (capture !== run) return;
    try {
      const state = await api("/api/voice/state");
      if (capture !== run) return;
      if (!state.local_ai_enabled || !state.backend) { discardCapture("Local AI paused or speech unavailable. Microphone released and recording discarded; typed text is kept."); return; }
      run.guardTimer = setTimeout(() => checkCapturePermission(run), 2000);
    } catch { if (capture === run) discardCapture("Local service could not confirm permission to continue. Microphone released and recording discarded; reconnect before retrying."); }
  }
  $("voice-record").addEventListener("click", async () => {
    if ($("voice-record").disabled) return;
    const run = {phase: "permission", chunks: [], count: 0, cancelled: false}; capture = run;
    message("Waiting for microphone permission. Discard cancels this attempt; nothing is recording yet."); controls();
    run.permissionTimer = setTimeout(() => { if (capture === run && run.phase === "permission") discardCapture("Microphone permission timed out. No recording kept; retry when ready."); }, 60000);
    try {
      run.context = new AudioContext({sampleRate: 16000});
      if (run.context.sampleRate !== 16000 || !run.context.audioWorklet) throw new Error("unsupported_audio");
      await run.context.resume();
      if (capture !== run) return;
      await run.context.audioWorklet.addModule("/voice-worklet.js");
      if (capture !== run) return;
      const readiness = await api("/api/voice/state");
      if (capture !== run) return;
      if (!readiness.local_ai_enabled || !readiness.backend) { discardCapture("Local AI is paused or speech unavailable. Enable it and refresh before recording. Typed text is kept."); return; }
      run.guardTimer = setTimeout(() => checkCapturePermission(run), 2000);
      const stream = await navigator.mediaDevices.getUserMedia({video: false, audio: {channelCount: 1, echoCancellation: true, noiseSuppression: true}});
      if (capture !== run || run.cancelled || document.hidden) { stream.getTracks().forEach(track => track.stop()); if (capture === run) discardCapture("Recording cancelled while this tab was hidden. Typed text is kept."); return; }
      run.stream = stream; clearTimeout(run.permissionTimer);
      run.source = run.context.createMediaStreamSource(stream);
      run.node = new AudioWorkletNode(run.context, "shake-bake-recorder", {channelCount: 1, channelCountMode: "explicit", outputChannelCount: [1]});
      run.node.port.onmessage = event => {
        if (capture !== run) return;
        const data = event.data;
        if (data.type === "pcm") {
          const chunk = new Uint8Array(data.buffer);
          if (chunk.length % 2 || run.count + chunk.length > maximum) { discardCapture("Recording exceeded its bound and was discarded. Typed text is kept."); return; }
          run.chunks.push(chunk); run.count += chunk.length;
          $("voice-timer").textContent = `${Math.floor(run.count / 32000)} / 120 seconds`;
        } else if (data.type === "done") finishCapture(run, data.reason);
      };
      run.node.onprocessorerror = () => { if (capture === run) discardCapture("Local recorder failed. Microphone released; typed text is kept."); };
      for (const track of stream.getTracks()) track.addEventListener("ended", () => { if (capture === run && run.phase === "recording") stopCapture(); });
      run.source.connect(run.node); run.node.connect(run.context.destination);
      run.phase = "recording";
      run.timer = setTimeout(stopCapture, 120000);
      $("voice-timer").textContent = "0 / 120 seconds";
      message("Recording on this computer. Stop before transcribing, or Discard to delete this recording."); controls();
    } catch (error) { if (capture === run) discardCapture(`${explain(error.name !== "Error" ? error.name : error.message)}. Typed text is kept.`); else release(run); }
  });
  $("voice-stop").addEventListener("click", stopCapture);
  function encode(data) {
    let text = "";
    for (let i = 0; i < data.length; i += 8192) text += String.fromCharCode(...data.subarray(i, i + 8192));
    return btoa(text);
  }
  async function poll(run) {
    if (task !== run || run.polling || !run.task_id) return;
    run.polling = true;
    try {
      const result = await api(`/api/voice/tasks/${run.task_id}`);
      if (task !== run) return;
      if (["RUNNING", "CANCELLING"].includes(result.state)) { run.polling = false; setTimeout(() => poll(run), 350); return; }
      if (!result.audio_discarded) throw new Error("Audio cleanup was not confirmed");
      if (run.cancelRequested) {
        await api(`/api/voice/tasks/${run.task_id}/discard`, {});
        if (task !== run) return;
        handles.delete(run.task_id); task = null; message("Transcription discarded. The owned worker ended and its temporary audio is closed. Typed text is kept."); controls(); return;
      }
      if (result.state === "DONE") {
        if (typeof result.transcript !== "string" || !result.transcript.trim() || new TextEncoder().encode(result.transcript).length > 6000 || result.receipt?.interpretation !== "unverified") throw new Error("Invalid transcription receipt");
        transcript = {raw: result.transcript, receipt: result.receipt, applied: false};
        $("voice-raw").textContent = transcript.raw; $("voice-corrected").value = transcript.raw;
        $("voice-review").hidden = false;
        message("Unverified transcript ready. Temporary audio discarded. Correct names, numbers and intent, then explicitly add it to your request.");
      } else message(`No new transcript: ${explain(result.code || result.state)}. Temporary audio discarded; typed text and any previous transcript are kept.`);
      task = null; controls();
    } catch (error) { if (task === run) { run.polling = false; run.uncertain = true; message(`Transcription status is uncertain: ${explain(error.message)}. Check transcription; audio will not be replayed.`); controls(); } }
  }
  async function check() {
    const run = task;
    if (!run) return;
    try {
      const state = await api("/api/voice/state");
      if (task !== run) return;
      const found = state.recent.find(item => item.request_id === run.request_id);
      if (!found) { task = null; message("No retained transcription found. This tab no longer holds audio. Expired or restarted work cannot be recovered; record again when ready."); controls(); return; }
      run.task_id = found.task_id; handles.add(run.task_id); while (handles.size > 8) handles.delete(handles.values().next().value); run.uncertain = false;
      if (run.cancelRequested) await api(`/api/voice/tasks/${run.task_id}/discard`, {});
      if (task === run) await poll(run);
    } catch (error) { if (task === run) { run.uncertain = true; message(`Cannot confirm transcription or cleanup: ${error.message}. Retry Check transcription.`); controls(); } }
  }
  $("voice-transcribe").addEventListener("click", async () => {
    if (!pcm || $("voice-transcribe").disabled) return;
    const run = {request_id: crypto.randomUUID().replaceAll("-", ""), cancelRequested: false}; task = run;
    const audio = {format: "pcm_s16le", sample_rate: 16000, channels: 1, pcm_base64: encode(pcm)}; pcm = null;
    message("Transcribing with the configured local backend, up to three minutes. No preparation or chat submission follows automatically."); controls();
    try {
      const started = await api("/api/voice/tasks", {request_id: run.request_id, audio});
      if (task !== run) return;
      if (!/^[a-f0-9]{32}$/.test(started.task_id)) throw new Error("Invalid transcription acknowledgement");
      run.task_id = started.task_id; handles.add(run.task_id); while (handles.size > 8) handles.delete(handles.values().next().value);
      if (run.cancelRequested) await api(`/api/voice/tasks/${run.task_id}/discard`, {});
      await poll(run);
    } catch (error) {
      if (task !== run) return;
      if (error.status === 400 && error.message !== "workbench_request_timeout") { task = null; message(`No transcription started: ${explain(error.message)}. Recording released; typed text is kept. Record again to retry.`); }
      else { run.uncertain = true; message("Start acknowledgement is uncertain. Check transcription or Discard; no audio will be replayed."); }
      controls();
    } finally { audio.pcm_base64 = ""; }
  });
  $("voice-check").addEventListener("click", check);
  $("voice-discard").addEventListener("click", async () => {
    discardCapture(); transcript = null; history = []; clearHistory(); $("voice-corrected").value = ""; $("voice-raw").textContent = ""; $("voice-review").hidden = true;
    const run = task; if (run) run.cancelRequested = true;
    const targets = [...handles]; let failed = false;
    for (const id of targets) {
      try { await api(`/api/voice/tasks/${id}/discard`, {}); handles.delete(id); }
      catch (error) { if (error.message === "unknown_or_expired_task") handles.delete(id); else failed = true; }
    }
    if (run && task === run) { run.polling = false; await check(); }
    else message(failed ? "Voice data cleared from this tab. Server discard is unconfirmed; retry Discard. Server transcripts expire after five minutes." : "Voice recording and transcript data discarded. Words already added to the request stay there for you to edit.");
    controls();
  });
  $("voice-corrected").addEventListener("input", controls);
  $("voice-add").addEventListener("click", () => {
    if ($("voice-add").disabled || !transcript) return;
    if (history.length >= 8) { message("Eight voice entries are retained in this tab. Discard voice data before adding another; words already in the request are kept."); return; }
    const corrected = $("voice-corrected").value;
    if (!appendTranscript(corrected)) { message("Transcript and request exceed the 6,000-byte input limit. Nothing was clipped or replaced; shorten the corrected transcript or request."); return; }
    history.push({raw_transcript: transcript.raw, corrected_transcript: corrected, receipt: transcript.receipt});
    transcript.applied = true; message("Corrected transcript added. Review the request, then choose Prepare locally or Review original. Nothing was sent to a chat."); controls();
  });
  $("voice-refresh").addEventListener("click", refresh);
  document.addEventListener("visibilitychange", () => { if (document.hidden && capture) discardCapture("Recording stopped and discarded because this tab was hidden. Typed text is kept."); });
  globalThis.addEventListener("pagehide", () => { discardCapture(); if (task?.task_id) api(`/api/voice/tasks/${task.task_id}/discard`, {}).catch(() => {}); });
  return {
    sync(state) {
      const wasConnected = connected; connected = state.connected; enabled = state.enabled; preparing = state.preparing;
      if (!enabled && capture) discardCapture("Local AI paused. Microphone released and recording discarded; typed text is kept.");
      if (!enabled) pcm = null;
      controls();
      if (connected && !wasConnected) refresh();
    },
    history: () => JSON.parse(JSON.stringify(history))
  };
};
