<h1 align="center">AgentTrace</h1>

<p align="center"><em>A flight recorder for agents that never explain themselves.</em></p>

<p align="center">
<img src="https://img.shields.io/github/stars/yasirusman85/AgentTrace?style=flat-square&color=111111&label=stars" alt="GitHub stars">
</p>

<p align="center"><strong>Records every decision, tool call, and execution step your agent makes, in one ordered timeline.</strong><br><sub>Local-first. No network calls. Pygments is the only dependency.</sub></p>

---

Your agent makes ten tool calls, writes three files, and makes four decisions. Then something breaks. You ask what happened, and the agent has no idea either.

AgentTrace puts a flight recorder inside your process. Each event gets an ID, a timestamp, an agent ID, input, output, and a duration, and all of them land in one list.

---

## Before / after

Without a recorder, a run leaves you with whatever your code returns and nothing else. One decorated function and one traced block:

```python
from agenttrace import trace, tracer

@trace(name="plan_task", agent_id="agent-1", type="decision")
def plan(goal):
    return {"steps": ["research", "write", "review"]}

plan("Build a weather agent")

with trace(name="fetch_weather", agent_id="agent-1", type="tool_call") as event:
    event["input"] = {"city": "London"}
    event["output"] = {"temp": 18, "condition": "cloudy"}

tracer.export_json("trace.json")
```

The trace file is a JSON list. This is the real output from that script (`durations` vary run to run):

```json
[
  {
    "id": "cc7d4c33-0159-4dc6-b7b3-71a24b079c83",
    "timestamp": 1797765339.2493365,
    "type": "decision",
    "agent_id": "agent-1",
    "name": "plan_task",
    "input": {
      "args": [
        "Build a weather agent"
      ],
      "kwargs": {}
    },
    "output": {
      "steps": [
        "research",
        "write",
        "review"
      ]
    },
    "duration_ms": 0.09609997505322099,
    "parent_id": null,
    "metadata": {}
  },
  {
    "id": "4a047e94-5f39-4f51-9004-9a0c6a0f7efb",
    "timestamp": 1797765339.2493365,
    "type": "tool_call",
    "agent_id": "agent-1",
    "name": "fetch_weather",
    "input": {
      "city": "London"
    },
    "output": {
      "temp": 18,
      "condition": "cloudy"
    },
    "duration_ms": 0.03860000288113952,
    "parent_id": null,
    "metadata": {}
  }
]
```

Then the summary command:

```text
$ python -m agenttrace timeline trace.json
{
  "total": 2,
  "by_type": {
    "decision": 1,
    "tool_call": 1
  },
  "by_agent": {
    "agent-1": 2
  },
  "avg_duration_ms": 0.06734998896718025,
  "max_duration_ms": 0.09609997505322099
}
```

---

## How it works

1. **Start.** `agenttrace/tracer.py` creates one `Tracer` and calls `start()` at import. Recording is on by default.
2. **Enter.** `trace` builds an event dict: `id` (uuid4), `timestamp`, `type`, `agent_id`, `name`, `input`, `output`, `duration_ms`, `parent_id`, and `metadata` (any extra keyword arguments). `record()` appends it, unless the tracer is stopped.
3. **Run.** In a `with trace(...) as event:` block, you fill `event["input"]` and `event["output"]` yourself. A decorated function gets `{"args": ..., "kwargs": ...}` as input and its return value as output.
4. **Exit.** `duration_ms` is the elapsed time in milliseconds. If an exception passes through, `output` becomes `{"error": "<message>"}`. The context manager lets the exception continue. The decorator re-raises it.
5. **Export.** `export_json()` writes the list as JSON. `export_html()` writes it as Pygments-highlighted JSON, or a plain `<pre>` block if Pygments is missing.

`type` is free text. The default is `execution_step`. There are no fixed rule IDs or check names. `parent_id` is set only when you pass it; nested calls are not linked automatically.

---

## Install

Install from source. The project is not packaged with `setup.py` or `pyproject.toml`, so run it from the repo root:

```bash
git clone https://github.com/yasirusman85/AgentTrace.git
cd AgentTrace
pip install -r requirements.txt
```

Run the tests:

```bash
python -m unittest discover -s tests
```

That was it.

---

## Usage

### Commands

| Command | What it does |
|---------|--------------|
| `python -m agenttrace run <script>` | Starts the tracer, runs the script as `__main__`, then stops the tracer. Nothing is written: the script has to call `tracer.export_json()` or `tracer.export_html()` itself. |
| `python -m agenttrace timeline <trace>` | Reads a trace JSON file and prints a stats object: `total`, `by_type`, `by_agent`, `avg_duration_ms`, `max_duration_ms`. |
| `python -m agenttrace export <trace> <out>` | Reads a trace JSON file and writes an HTML table with one row per event. |

Each command takes `-h` / `--help`. The top-level parser is `agenttrace`, and `python -m agenttrace` runs the same CLI from the repo root.

### Python API

| Name | What it does |
|------|--------------|
| `trace(name, agent_id=None, type="execution_step", parent_id=None, **metadata)` | Context manager or decorator that records one event. |
| `tracer.start()` / `tracer.stop()` | Turn recording on or off. |
| `tracer.get_timeline()` | Returns a `Timeline` of a copy of the events. |
| `tracer.export_json(path)` | Writes the events as JSON with indent 2. |
| `tracer.export_html(path)` | Writes the events as Pygments-highlighted JSON, or a plain `<pre>` block without Pygments. |
| `Timeline.filter_by_type(t)`, `filter_by_agent(a)`, `sort(key, reverse)`, `slice(start, end)` | Each returns a new `Timeline`. |
| `Timeline.stats()` | Returns the summary dict shown by `python -m agenttrace timeline`. |

`tracer` and `trace` are importable from `agenttrace`. `Timeline` is too.

---

## FAQ

**Do I have to trace every function?**
No. Wrap the entry points that matter with `@trace` or `with trace():`. Nested calls are not linked for you, so pass `parent_id` if you want a tree.

**Does it need a network, an API key, or a config file?**
No. The source makes no network calls and reads no config. Pygments is listed in `requirements.txt`, and the code imports it only inside `export_html()`, so the tracer still works without it.

**Does `python -m agenttrace run` save a trace?**
No. It records into the in-process tracer, stops it when the script ends, and exits. Call `tracer.export_json("trace.json")` in your script before it finishes.

**What does the exit code mean?**
`agenttrace` returns 0 when the command succeeds. A bad argument exits 2 from argparse. If the script under `run` raises, the exception is not caught: the tracer is stopped and Python prints the traceback and exits 1.

**Is it safe for production?**
Appends go through a lock, so the event list stays consistent across threads. The events stay in memory with no size limit, and nothing in the package clears them. A long-running process keeps growing until it exits, so export and restart it when that matters.

---

## License

No license file yet.
