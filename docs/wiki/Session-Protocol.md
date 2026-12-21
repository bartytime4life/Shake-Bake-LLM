[Shake & Bake](../../README.md)　 /　[Engineering manual](Home.md)　 /　Workbench

# 05 · Session protocol

**Keep three facts separate** · An accepted request has a handle. A completed job has a state. Its outcome determines what evidence can be used.

```mermaid
sequenceDiagram
  participant U as Workbench
  participant C as Controller
  participant R as Runner
  U->>C: Connect approved directory
  C-->>U: Project identity
  U->>C: Start task with exact request
  C->>R: Start one owned job
  C-->>U: 202 and task handle
  loop While active
    U->>C: Read task by handle
    C-->>U: Current state
  end
  R-->>C: Bounded result
  C->>C: Check ownership and hashes
  U->>C: Read terminal result
  C-->>U: State, outcome and limitations
```

## Native browser contract

| Operation | Wire route | Responsibility |
| --- | --- | --- |
| Bootstrap | `GET /` then `GET /api/state` | Establish browser session and read current state |
| Approve | `POST /api/projects` | Owner supplies label and absolute path |
| Prepare | `POST /api/tasks` | Bind `project_id`, `task` and `task_kind` |
| Observe | `GET /api/tasks/<id>` | Read existing work without creating another job |
| Cancel | `POST /api/tasks/<id>/cancel` | Request cancellation of the owned runner |
| Check failure | `POST /api/troubleshoot` | Synchronous location report with optional working directory |

The handler checks local origin and session ownership. Never put live session values into examples or issue reports. UI helper names such as `/api/start` are not wire endpoints. Inspect [gui.py · 422–512](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/gui.py#L422-L512) and the [HTTP reference](../api-reference.md).

## Recovery decisions

- **Busy** · One active task is admitted. Inspect the active handle. Wait or explicitly cancel it. There is no automatic retry queue.
- **Ambiguous timeout** · A browser timeout can occur after admission. Select **Retry connection**, inspect actual project and recent job state, then decide whether a new start is necessary. Never replay a POST merely because the acknowledgement was lost.
- **Expired handle** · Up to eight jobs are retained. A non-active job older than 300 seconds from creation can disappear at lookup. Reconnect missing roots after service restart. A fresh task is a new capture.
- **Done with an error** · Inspect `outcome` independently of `state`. The runner can return `ANSWER`, `ABSTAIN`, `DENY` or `ERROR`. A preparation result still sets `final_answer_ready` false. Cancellation of the owned process does not prove daemon work stopped.

Inspect [helper.py · 198–223](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/helper.py#L198-L223) and [helper.py · 264–322](https://github.com/bartytime4life/Shake-Bake-LLM/blob/336cfa4002344cca03f475a89a60758d4f8f8e3a/src/shake_bake/helper.py#L264-L322). The supervisor checks for a running child older than 46 seconds on refresh. That threshold is distinct from the 15-second browser request deadline and the 5-second source walk.

## Optional assistant adapter

The official stdio adapter exposes `list_projects`, `start_task`, `get_result`, `fetch_evidence` and `cancel_task`. Fetch up to ten captured records per request. A GUI folder approval alone does not grant shared adapter access. Compare the explicitly exposed projects to the owner’s intended scope. The failed-run locator is browser-side functionality outside these five tools.

[Adapter implementation](../../src/shake_bake/mcp_server.py) · [Shared setup](../shared-coordinator.md) · [Helper contract](../helper-contract.md)

---

← [04 · Ollama routing](Model-Routing.md)　 ·　[Contents](Home.md)　 ·　[06 · Failure analysis](Failure-Analysis.md) →
