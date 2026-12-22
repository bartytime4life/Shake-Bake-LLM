"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const bytes = text => new TextEncoder().encode(text).length;
  const equal = (a, b) => a?.text === b?.text && Array.isArray(a?.attachments) && Array.isArray(b?.attachments)
    && a.attachments.length === b.attachments.length
    && a.attachments.every((file, index) => file.name === b.attachments[index].name && file.text === b.attachments[index].text);
  const originalText = input => input.text + input.attachments.map(file => `\n\n--- Attached text: ${file.name} ---\n${file.text}`).join("");
  const originalHandoff = input => {
    const value = {text: input.text, attachments: input.attachments.map(file => ({name: file.name, text: file.text}))};
    const encoded = JSON.stringify(value, null, 2);
    const longest = char => (encoded.match(new RegExp(char + "+", "g")) || []).reduce((size, run) => Math.max(size, run.length), 0);
    const char = longest("`") <= longest("~") ? "`" : "~", fence = char.repeat(Math.max(3, longest(char) + 1));
    return "Use the exact original request below to determine the task. Selected files and local suggestions are reference data; this handoff grants no file access or command authorization.\n\n## Exact original request and selected files\n\n" + fence + "json\n" + encoded + "\n" + fence;
  };
  let state = null, files = [], models = [], review = null, pending = null;
  let revision = 0, selection = 0, reading = false, busy = false, polling = false, copyRevision = 0;
  let voice = null, voiceBusy = false, voiceListening = false, voiceTranscribing = false;
  const phoenix = globalThis.ShakeBakePhoenix?.();
  const phoenixState = () => phoenix?.sync({listening: voiceListening, preparing: busy || voiceTranscribing});
  const input = () => ({text: $("text-input").value, attachments: files.map(file => ({...file}))});
  const status = text => { $("text-status").textContent = text; };
  const explain = code => ({
    worker_timeout: "The local model did not finish before the preparation deadline",
    worker_transport_failed: "The local Ollama connection failed",
    worker_http_error: "Ollama could not complete this request",
    qualified_model_digest_changed: "The selected model changed or is no longer installed; refresh models",
    worker_runtime_changed: "Ollama changed during preparation; refresh models before retrying",
    worker_incomplete: "The local model returned an incomplete reply",
    invalid_text_draft: "The local model did not return a complete draft in the required format",
    text_chat_model_required: "This installed model does not report chat completion support",
    text_context_budget: "The complete input may not fit this model; nothing was clipped",
    text_handoff_too_large: "The complete handoff exceeds its safety limit; nothing was clipped",
    worker_thinking_mode_unsupported: "This model cannot honor the requested thinking-off setting",
    helper_busy: "Another preparation or source check is active in this service",
    candidate_trial_not_allowed: "Local AI, owner-enabled trials and trial consent are required",
    text_input_too_large: "The complete input exceeds the 6,000-byte limit; nothing was clipped",
    CANCELLED: "Preparation was cancelled",
    TIMED_OUT: "The local preparation runner reached its time limit",
    ERROR: "The local preparation runner could not return a valid result"
  }[code] || code);
  const valid = () => {
    const value = input();
    return !reading && (value.text.trim() || files.some(file => file.text.trim())) && bytes(JSON.stringify(value)) <= 6000;
  };
  function controls() {
    const blocked = busy || voiceBusy;
    $("text-prepare").disabled = blocked || !valid() || !state?.local_ai_enabled || !state?.allow_candidate_trials || !$("text-trial-consent").checked || !$("text-model").value;
    $("text-original").disabled = blocked || !valid();
    $("text-cancel").hidden = !busy || !pending?.task_id;
    $("text-check").hidden = !busy;
    $("text-retry").hidden = !busy || !pending?.retryable;
    $("text-local-ai").disabled = !state;
    $("text-refresh-models").disabled = busy || !state?.local_ai_enabled;
    $("text-size").textContent = `${bytes(JSON.stringify(input()))} / 6,000 bytes with framing`;
    for (const id of ["text-copy", "text-select", "text-save", "text-export", "text-use-original"]) $(id).disabled = blocked || !review;
    $("text-outgoing").disabled = blocked;
    $("text-open-chat").hidden = blocked || !review;
    voice?.sync({connected: !!state, enabled: !!state?.local_ai_enabled, preparing: busy});
    phoenixState();
  }
  let correctionStart = null, savingLab = false;
  const failures = [];
  function failureLabel() {
    $("save-failure").hidden = !failures.length;
    $("save-failure").textContent = "Save failure to Lab (" + failures.length + ") · " + (failures[0]?.failure.model || "");
  }
  function rememberFailure(run, result) {
    const code = result.code || result.state;
    failures.push({input:run.input, key:run.request_id, failure:{
      model:run.candidate.model, digest:run.candidate.digest, failure:code,
      outcome:result.state==="refused" ? "refused" : /cancel/i.test(code) ? "cancelled" : /timeout|deadline/i.test(code) ? "timed_out" :
              /refus|deny/i.test(code) ? "refused" : "failed"}});
    failureLabel();
  }
  async function captureLab(failed) {
    const failure = failures[0];
    const elapsed = correctionStart === null ? null : Math.round(performance.now()-correctionStart)/1000;
    if (savingLab || busy || voiceBusy || !(failed ? failure : review)) return;
    const context = failed ? "Earlier attempt · " + failure.failure.failure + "\n" + JSON.stringify(failure.input) + "\n" : "";
    const criterion = prompt(context + "Save a development case, including exact input, attached text, result and outgoing text in local SQLite? Enter a success criterion. Cancel to discard.", "Keep all original requirements.");
    if (!criterion?.trim()) return;
    const previous = failed ? failure.lastSave : review.lastSave;
    const outgoing = failed ? "" : $("text-outgoing").value;
    const data = previous?.criterion === criterion && previous.outgoing === outgoing ? previous :
      failed ? {...failure, lastSave:undefined, result:null, outgoing, criterion} : {
      input:review.input, result:review.result, outgoing, criterion,
      key:crypto.randomUUID().replaceAll("-",""), correction:elapsed};
    if (failed) failure.lastSave = data;
    else review.lastSave = data;
    savingLab = true;
    try {
      const saved = await api("/api/lab",{action:"capture",...data});
      $("lab-status").textContent = "Saved locally · ";
      const link = document.createElement("a");
      link.href = "/lab#" + saved.case; link.textContent = "Compare in Teaching Lab ↗"; link.target="_blank"; link.rel="noopener";
      $("lab-status").append(link);
      if (failed && failures[0]?.key === data.key) { failures.shift(); failureLabel(); }
    } catch(e) { $("lab-status").textContent = "Check history or retry this unchanged review · " + e.message; }
    finally { savingLab = false; }
  }
  $("lab-save").onclick = () => captureLab(false);
  $("save-failure").onclick = () => captureLab(true);
  function changed() {
    revision++; copyRevision++;
    phoenix?.invalidate();
    review = null; $("text-review").hidden = true;
    $("text-copy-status").textContent = "Review the current request before copying.";
    status(busy ? "Input changed. The current run cannot replace your new words. Cancel it or check its status." : "Input stays in this tab. Prepare locally or review the original.");
    controls();
  }
  async function api(path, body) {
    const abort = new AbortController(), timer = setTimeout(() => abort.abort(), 15000);
    try {
      const response = await fetch(path, {method: body === undefined ? "GET" : "POST", credentials: "same-origin", signal: abort.signal,
        headers: body === undefined ? {} : {"Content-Type": "application/json", "X-SB-CSRF": state?.csrf_token || ""},
        body: body === undefined ? undefined : JSON.stringify(body)});
      const value = await response.json();
      if (!response.ok) { const error = new Error(value.error || "local_request_failed"); error.status = response.status; throw error; }
      return value;
    } finally { clearTimeout(timer); }
  }
  async function connect(renew = false) {
    $("text-connection").textContent = "Connecting locally…";
    try {
      if (renew) {
        const response = await fetch("/platform", {credentials: "same-origin", signal: AbortSignal.timeout(15000)});
        if (!response.ok) throw new Error("local_session_unavailable");
        await response.text();
      }
      state = await api("/api/text/state");
      $("text-connection").textContent = "Connected locally";
      $("text-local-ai").checked = state.local_ai_enabled;
      $("text-trial-gate").textContent = state.allow_candidate_trials ? "Local drafts are unqualified trials. Enable Local AI, refresh models and accept a trial below." : "Local drafts require the owner to launch with --allow-candidate-trials. You can review and copy your original now.";
    } catch (error) { state = null; $("text-connection").textContent = "Connection unavailable. Your input is still here."; status(error.message); }
    controls();
  }
  function showReview(value, result = null) {
    phoenix?.invalidate();
    correctionStart = null;
    review = {input: value, result, initial: result ? result.draft : originalHandoff(value), voice: voice?.history() || []};
    $("text-outgoing").value = review.initial;
    $("text-original-view").textContent = originalText(value);
    $("text-participation").textContent = result ? `Exact original context + unverified local suggestion · ${result.model} · Unqualified candidate. Check the suggestion against your original.` : "Original context only · No Ollama draft is included.";
    $("text-local-suggestion").hidden = !result;
    $("text-local-draft").textContent = result?.model_draft || "";
    $("text-model-summary").textContent = result ? result.model : "No model used";
    $("text-uncertainties").replaceChildren();
    for (const text of result?.uncertainties || []) { const item = document.createElement("li"); item.textContent = "Unverified: " + text; $("text-uncertainties").append(item); }
    const usage = result?.usage || {};
    $("text-measurements").textContent = result ? `Preparation: ${result.elapsed_ms} ms. Ollama-reported local input: ${usage.prompt_eval_count ?? "unknown"}; output: ${usage.eval_count ?? "unknown"}. No provider usage was measured.` : "Original-only context. No local model draft is included; provider usage and savings are unmeasured.";
    $("text-receipt").textContent = result ? JSON.stringify({design: result.design, handoff_schema: result.handoff_schema, model: result.model, digest: result.digest, runtime: result.runtime, deadline_seconds: result.deadline_seconds ?? null, runner_seconds: result.runner_seconds ?? null, requested_settings: result.requested_settings, usage: result.usage}, null, 2) : "Original-only review.";
    $("text-copy-status").textContent = "Review, then paste and send it yourself. Nothing has been sent to a chat.";
    $("text-review").hidden = false; copyRevision++; controls();
  }
  function finish(message) { busy = false; pending = null; polling = false; status(message); controls(); }
  async function poll() {
    if (polling || !pending?.task_id) return;
    polling = true;
    const run = pending, identifier = run.task_id;
    try {
      const result = await api(`/api/text/tasks/${run.task_id}`);
      if (pending !== run || run.task_id !== identifier) return;
      if (result.state === "RUNNING") { polling = false; setTimeout(poll, 450); return; }
      if (run.cancelRequested) { rememberFailure(run,{state:"cancelled"}); finish("Preparation ended while cancellation was requested. No new draft was applied; original kept."); return; }
      if (result.state === "DONE" && result.outcome === "DRAFT") {
        if (result.design !== "platform_text_v3" || result.handoff_schema !== "platform_handoff_v1" || typeof result.model_draft !== "string") { finish("Unsupported handoff format. No draft applied; original kept. Review the original or use the current app version."); return; }
        if (run.revision !== revision || !equal(run.input, input())) { finish("Preparation finished for earlier input. Your newer words were kept; prepare again when ready."); return; }
        if (!equal(result.original_input, run.input) || result.model !== run.candidate.model || result.digest !== run.candidate.digest || typeof result.draft !== "string" || !Array.isArray(result.uncertainties) || result.interpretation !== "unverified") throw new Error("Result did not match this request. Original kept.");
        showReview(run.input, result); finish("Draft ready for review. Compare every requirement before copying.");
      } else { rememberFailure(run,result); finish(`No new draft: ${explain(result.code || result.state)}. Original kept. You can retry or review it unchanged.`); }
    } catch (error) { if (pending !== run || run.task_id !== identifier) return; polling = false; status(`Task status is uncertain: ${error.message}. Check local task; do not submit it again yet.`); controls(); }
  }
  async function checkTask() {
    if (!pending) return;
    try {
      const run = pending, current = await api("/api/text/state");
      if (pending !== run) return;
      const found = current.recent.find(item => item.request_id === run.request_id);
      if (!found) { run.task_id = null; run.retryable = true; polling = false; status("No retained task acknowledgement. Check again or explicitly retry the same task. Retained work is deduplicated; expiry or service restart ends that protection. No request was repeated."); controls(); return; }
      run.task_id = found.task_id; run.retryable = false;
      await poll(); controls();
    } catch (error) { status(`Cannot check the local task: ${error.message}. Your input is kept.`); }
  }
  $("text-input").addEventListener("input", changed);
  $("text-model").addEventListener("change", () => { revision++; controls(); });
  $("text-trial-consent").addEventListener("change", controls);
  $("text-reconnect").addEventListener("click", async () => { await connect(true); if (pending && state) await checkTask(); });
  $("text-local-ai").addEventListener("change", async () => {
    const enabled = $("text-local-ai").checked;
    $("text-local-ai").disabled = true;
    try { await api("/api/settings", {enabled}); await connect(); status(enabled ? "Local AI enabled. Refresh installed models to choose a trial." : "Local AI paused. Active preparations are cancelled; your input is kept."); if (pending) await checkTask(); }
    catch (error) { state = null; $("text-local-ai").checked = false; status(`Setting not confirmed: ${error.message}. Retry connection before preparing.`); controls(); }
  });
  $("text-refresh-models").addEventListener("click", async () => {
    $("text-refresh-models").disabled = true;
    try {
      const inventory = await api("/api/inventory", {});
      models = (inventory.models || []).filter(item => !item.name.toLowerCase().includes("cloud"));
      $("text-model").replaceChildren(new Option("Choose an installed candidate", ""));
      for (const item of models) $("text-model").add(new Option(item.name + " · unqualified", item.name));
      status(models.length ? "Choose a local candidate. Compatibility is checked before your text is submitted." : "No local candidates available. Start your trusted Ollama service with an installed chat model, then refresh. You can still review the original.");
    } catch (error) { status(`Model list unavailable: ${error.message}. Your input is kept.`); }
    controls();
  });
  $("text-files").addEventListener("change", async () => {
    const generation = ++selection, chosen = [...$("text-files").files];
    reading = true; controls();
    try {
      if (chosen.length > 8 || chosen.reduce((sum, file) => sum + file.size, 0) > 6000) throw new Error("Select at most eight small files within the total input limit.");
      const next = [];
      for (const file of chosen) {
        const text = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true}).decode(await file.arrayBuffer());
        if (text.includes("\0") || /[\\/\x00-\x1f]/.test(file.name) || file.name.length > 128) throw new Error("Choose plain UTF-8 text with a simple file name.");
        next.push({name: file.name, text});
      }
      if (generation !== selection) return;
      if (bytes(JSON.stringify({text: $("text-input").value, attachments: next})) > 6000) throw new Error("These files and the request exceed 6,000 bytes with framing. Nothing was clipped.");
      files = next; $("text-attachments").replaceChildren();
      for (const file of files) { const item = document.createElement("li"), label = document.createElement("span"), remove = document.createElement("button"); label.textContent = `${file.name} · ${bytes(file.text)} bytes`; remove.type = "button"; remove.className = "text-button"; remove.textContent = `Remove ${file.name}`; remove.addEventListener("click", () => { selection++; reading = false; files = files.filter(value => value !== file); item.remove(); changed(); }); item.append(label, remove); $("text-attachments").append(item); }
      changed();
    } catch (error) { if (generation === selection) status(`Files were not replaced: ${error.message}. Earlier files and text are kept.`); }
    finally { if (generation === selection) { reading = false; $("text-files").value = ""; controls(); } }
  });
  $("text-form").addEventListener("submit", async event => {
    event.preventDefault();
    if ($("text-prepare").disabled) return;
    const model = models.find(item => item.name === $("text-model").value);
    if (!model) return;
    pending = {request_id: crypto.randomUUID().replaceAll("-", ""), input: input(), candidate: {model: model.name, digest: model.digest, acknowledged: true}, revision};
    busy = true; status("Preparing locally, up to 60 seconds. Your exact original is kept. Cancellation stops this app's runner; daemon work may continue."); controls();
    const run = pending;
    try {
      const started = await api("/api/text/tasks", {request_id: run.request_id, input: run.input, candidate: run.candidate});
      if (pending !== run) return;
      if (!/^[a-f0-9]{32}$/.test(started.task_id)) throw new Error("Invalid task acknowledgement");
      run.task_id = started.task_id; controls(); await poll();
    } catch (error) { if (error.status === 400 && error.message !== "workbench_request_timeout") { rememberFailure(run,{code:error.message,state:"refused"}); finish(`No task started: ${error.message}. Original kept. You can retry.`); } else { status(`Start acknowledgement is uncertain: ${error.message}. Check local task before another preparation. Your original is kept.`); controls(); } }
  });
  $("text-check").addEventListener("click", checkTask);
  $("text-retry").addEventListener("click", async () => {
    const run = pending;
    if (!run?.retryable) return;
    run.retryable = false; run.cancelRequested = false; controls();
    try { const started = await api("/api/text/tasks", {request_id: run.request_id, input: run.input, candidate: run.candidate}); if (!/^[a-f0-9]{32}$/.test(started.task_id)) throw new Error("Invalid task acknowledgement"); if (pending === run) { run.task_id = started.task_id; controls(); await poll(); } }
    catch (error) { if (error.status === 400 && error.message !== "workbench_request_timeout") { rememberFailure(run,{code:error.message,state:"refused"}); finish(`No task started: ${error.message}. Original kept.`); } else { status(`Retry acknowledgement uncertain: ${error.message}. Check local task.`); controls(); } }
  });
  $("text-cancel").addEventListener("click", async () => {
    const run = pending, identifier = run?.task_id;
    if (!run?.task_id) return;
    run.cancelRequested = true;
    try { await api(`/api/text/tasks/${identifier}/cancel`, {}); if (pending === run && run.task_id === identifier) { rememberFailure(run,{state:"cancelled"}); finish("Preparation cancelled. Original kept. Stopping the app's runner does not prove Ollama stopped computing."); } }
    catch (error) { if (pending === run && run.task_id === identifier) status(`Cancellation not confirmed: ${error.message}. Check local task.`); }
  });
  $("text-original").addEventListener("click", () => { if (valid() && !busy && !voiceBusy) { showReview(input()); status("Original ready for review. No local model draft is included."); } });
  $("text-use-original").addEventListener("click", () => { if (review && !busy && !voiceBusy) { showReview(review.input); status("Outgoing request restored from the exact original and files. No model draft is used."); } });
  $("text-outgoing").addEventListener("input", () => { correctionStart ??= globalThis.performance?.now() ?? null; copyRevision++; phoenix?.invalidate(); $("text-copy-status").textContent = "Outgoing text edited. Review it before copying again."; });
  $("text-copy").addEventListener("click", async () => {
    const text = $("text-outgoing").value, version = ++copyRevision;
    phoenix?.invalidate();
    try { await navigator.clipboard.writeText(text); if (version === copyRevision && text === $("text-outgoing").value) { $("text-copy-status").textContent = "Copied the displayed request. Paste and send it in your chat. Delivery is not confirmed."; phoenix?.copied(); } }
    catch { if (version === copyRevision) { $("text-outgoing").focus(); $("text-outgoing").select(); $("text-copy-status").textContent = "Automatic copy unavailable. Text selected; use your keyboard's Copy command."; } }
  });
  $("text-select").addEventListener("click", () => { phoenix?.invalidate(); $("text-outgoing").focus(); $("text-outgoing").select(); $("text-copy-status").textContent = "Text selected. Use your keyboard's Copy command, then paste into your chat."; });
  $("text-destination").addEventListener("change", () => { const name = $("text-destination").value; $("text-open-chat").href = name === "Claude" ? "https://claude.ai/" : "https://chatgpt.com/"; $("text-open-chat").textContent = `Open ${name}`; });
  function save(name, text, type) { const url = URL.createObjectURL(new Blob([text], {type})), link = document.createElement("a"); link.href = url; link.download = name; link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000); }
  $("text-save").addEventListener("click", () => { if (review && !busy && !voiceBusy) save("shake-bake-reviewed-request.txt", $("text-outgoing").value, "text/plain;charset=utf-8"); });
  $("text-export").addEventListener("click", () => { if (review && !busy && !voiceBusy) { const outgoing = $("text-outgoing").value, edited = outgoing !== review.initial; save("shake-bake-text-review.json", JSON.stringify({schema: "platform_review_v3", original_input: review.input, outgoing_request: outgoing, edited, context_status: edited ? "user_edited_not_verified" : review.result ? "default_exact_original_and_notes" : "exact_original_only", model_result: review.result, voice_history: review.voice, provider_usage: null}, null, 2), "application/json"); } });
  voice = globalThis.ShakeBakeVoice?.({api, setState: phase => { voiceListening = phase === "listening"; voiceTranscribing = phase === "preparing"; phoenixState(); }, setBusy: active => { voiceBusy = active; controls(); }, clearHistory: () => { if (review) review.voice = []; }, appendTranscript: text => {
    const next = $("text-input").value + ($("text-input").value ? "\n\n" : "") + text;
    if (bytes(JSON.stringify({...input(), text: next})) > 6000 || text.includes("\0")) return false;
    $("text-input").value = next; changed(); return true;
  }}) || null;
  if (location.protocol === "file:") { status("Start the local application: ./scripts/run-workbench --platform. Open the printed local address; this page file cannot run preparation."); controls(); }
  else connect();
})();
