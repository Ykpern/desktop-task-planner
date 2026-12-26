# Desktop Task Planner

A task list becomes more useful when changes are recorded instead of only retaining its current state. This planner demonstrates simple task management plus an event-based completion history.

[![Tests](https://github.com/Ykpern/desktop-task-planner/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/desktop-task-planner/actions/workflows/tests.yml)

## Run the application

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/desktop-task-planner.git
cd desktop-task-planner
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## A two-task planning session

The example adds Design and Implement, then toggles Design. Completion rises to one half; Implement remains open and the journal records one completed task.

- Core completion result: `0.5` (`completion`)
- Current open task titles: `["Implement"]` (`engineering_analysis.open`)
- Completed task count: `1` (`engineering_analysis.completed`)

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "events": [
    {
      "action": "add",
      "title": "Design"
    },
    {
      "action": "add",
      "title": "Implement"
    },
    {
      "action": "toggle",
      "index": 0
    }
  ]
}
```

`events` contains actions such as `add` with a title and `toggle` with a zero-based task index.

## Try it yourself

Add three tasks, finish one and reopen another. Check how the journal changes without changing creation order.

## Task state versus a change journal

The task model adds and toggles records. The planner session replays events and derives completion status at every step. The independent journal records creation and completion sequence indices and calculates elapsed event steps, distinguishing open work from completed work.

Sequence indices provide a deterministic history even without a clock. Reopening an item must change its completion status without rebasing the event at which it was created.

### Task event journal

The task history records completion by event index, distinguishing open tasks and completed tasks rather than measuring real elapsed time.

```mermaid
flowchart TD
    A["Start empty task list"] --> B{"Next planner event?"}
    B -->|No| H["Separate open and completed tasks"]
    B -->|Yes| C{"Action type"}
    C -->|Add| D["Validate title and record creation index"]
    C -->|Toggle| E{"Task currently completed?"}
    E -->|Yes| F["Clear completion index"]
    E -->|No| G["Set completion index"]
    D --> J["Append completed-count journal entry"]
    F --> J
    G --> J
    J --> B
    H --> I["Compute completion steps"]
    I --> K["Journal, open tasks and mean completion"]
```

## Implementation entry points

- [`task_model.py`](task_model.py) — Replay add and toggle. Code: `add`, `toggle`, `run`.
- [`planner_session.py`](planner_session.py) — Open tasks and completion metrics (scenario orchestration). Code: `base_run`, `run`.
- [`completion_journal.py`](completion_journal.py) — Build completion journal. Code: `Task`, `replay`, `analyze`.

<details>
<summary>Open the local workbench — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## What this prototype does not provide

Completion duration is measured in event steps, not wall-clock time. The local desktop interface does not provide multi-user synchronization.

## Automated checks

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_task_model.py
python test_planner_session.py
python test_server.py
python test_completion_journal.py
python test_client.py
python test_batch_runner.py
```

[`test_completion_journal.py`](test_completion_journal.py) checks the sample invariants, including:

```python
self.assertEqual(report['completed'], 1)
self.assertEqual(report['open'], ['Implement'])
```
