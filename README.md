# Desktop Task Planner

[![Tests](https://github.com/Ykpern/desktop-task-planner/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/desktop-task-planner/actions/workflows/tests.yml)

A task list becomes more useful when changes are recorded instead of only retaining its current state. This planner demonstrates simple task management plus an event-based completion history.

## How it works

The task model adds and toggles records. The planner session replays events and derives completion status at every step. The independent journal records creation and completion sequence indices and calculates elapsed event steps, distinguishing open work from completed work.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/desktop-task-planner.git
cd desktop-task-planner
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`events` contains actions such as `add` with a title and `toggle` with a zero-based task index.

| Field | Shape in the fixture |
| --- | --- |
| `events` | array (3 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `completion` | Core completion result | `0.5` |
| `engineering_analysis.open` | Current open task titles | `["Implement"]` |
| `engineering_analysis.completed` | Completed task count | `1` |

The `engineering_analysis` section comes from `completion_journal.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add three tasks, finish one and reopen another. Check how the journal changes without changing creation order.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`task_model.py`](task_model.py) | Replay add and toggle. |
| [`planner_session.py`](planner_session.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`completion_journal.py`](completion_journal.py) | Build completion journal. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

The scenario and `completion_journal.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_completion_journal.py`](test_completion_journal.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['completed'], 1)
self.assertEqual(report['open'], ['Implement'])
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_task_model.py
python test_planner_session.py
python test_server.py
python test_completion_journal.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Completion duration is measured in event steps, not wall-clock time. The local desktop interface does not provide multi-user synchronization.
