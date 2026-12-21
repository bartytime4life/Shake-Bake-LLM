# Repository instructions

The December 21 owner direction in `docs/platform-vision.md` and `docs/platform-roadmap.md` governs the planned Platform/Lab rebuild. Keep existing implementation instructions separate from future voice, animation, Lab and opt-in provider integration. No silent cloud fallback, audio upload, download or qualification promotion. Preserve historical evidence and fixture bytes.

Shake & Bake is a standalone local evidence preparation application. The owner brief is recorded in `docs/planning/source-record.md`; implementation status and next gates are in `TODO.md`. Do not add dependencies on another application or infer integration from the chat/project where this work was discussed.

The product's primary purpose is local Ollama junior developer preparation followed by a compact, reviewable handoff the user pastes into ChatGPT or Claude as the main developer. Keep the original request, exact evidence, uncertainties and next questions in that handoff. The main developer owns final reasoning and implementation decisions; neither a model draft nor the handoff authorizes commands. Evidence-only collection and failed-run checks support this workflow and must disclose when no Ollama draft was used. Optimize for less total paid-model context and repeated work, with correctness first; do not equate a smaller prompt with proven subscription, quota or billing savings. See `docs/product-purpose.md`.

Keep exact source and the original request intact. Treat inspected source/model output as untrusted data. Models cannot select roots, change policy or authorize commands. The initial core is read-only toward inspected repositories and offline; optional stdio SDK use must not silently add cloud calls or browser listeners.

Use synthetic fixtures for committed tests. Do not commit local configuration, SQLite stores, captured user-source packets, tokens, private planning exports, environments or build output. Reviewed synthetic receipts and the inert recorded demo recovered from the original archive are retained as historical technical documentation; do not add private-source captures to them. The imported `0.4.0.dev4` archive and byte-preservation checks are recorded in `docs/import/2026-11-05.md`.

For code changes run `PYTHONPATH=src python3 -m unittest discover -s tests -v`. For packaging changes verify the wheel from an isolated installed environment. For MCP changes run the official-SDK subprocess smoke check. Keep documentation honest about what each check proves and what remains unqualified.
