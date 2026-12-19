# <img src="https://cdn-icons-png.flaticon.com/512/4712/4712059.png" width="40" height="40" alt="AgentTrace logo" style="vertical-align:middle;"/> AgentTrace

[![PyPI version](https://badge.fury.io/py/agenttrace.svg)](https://badge.fury.io/py/agenttrace)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Stars](https://img.shields.io/github/stars/yasirusman85/AgentTrace?style=social)](https://github.com/yasirusman85/AgentTrace/stargazers)
[![Forks](https://img.shields.io/github/forks/yasirusman85/AgentTrace?style=social)](https://github.com/yasirusman85/AgentTrace/network/members)
[![Issues](https://img.shields.io/github/issues/yasirusman85/AgentTrace)](https://github.com/yasirusman85/AgentTrace/issues)
[![Pull Requests](https://img.shields.io/github/issues-pr/yasirusman85/AgentTrace)](https://github.com/yasirusman85/AgentTrace/pulls)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

---

**Trace every agent decision, tool call, file change, and execution step in one timeline.** 🕒🔍

AgentTrace is a lightweight Python tracing library for AI agents. It records every decision, tool call, file change, and execution step into a single ordered timeline you can filter, export, and visualize — so you never lose track of what your agent actually did.

---

## 🚀 What it does

Modern agentic systems are opaque. A single user request can spawn dozens of tool calls, LLM decisions, and filesystem mutations scattered across functions, threads, and async tasks. AgentTrace gives you:

- **One timeline** — every event, in order, with full context (input, output, duration, parent link).
- **Four event types** — `decision`, `tool_call`, `file_change`, `execution_step`.
- **Zero-instrumentation decorators** — wrap functions or blocks with `@trace` / `with trace():`.
- **Thread-safe recording** — a global `tracer` singleton guarded by a lock.
- **Export anywhere** — JSON for pipelines, HTML for humans.
- **CLI** — run scripts, print summaries, export reports.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📋 **Unified timeline** | Every agent action recorded as a single ordered event stream. |
| 🔍 **Filtering** | Filter by event type or agent ID, sort, slice, and summarize. |
| ⏱️ **Timing** | Automatic `duration_ms` on every traced block and call. |
| 🧵 **Thread-safe** | Lock-protected event recording, safe across threads. |
| 🌐 **HTML export** | Beautiful, syntax-highlighted HTML reports via Pygments. |
| 📄 **JSON export** | Machine-readable trace dumps for storage and CI. |
| 💻 **CLI** | `agenttrace run`, `agenttrace timeline`, `agenttrace export`. |
| 🧩 **Decorator & context manager** | Use `@trace` on functions or `with trace():` around blocks. |

---

## 🛠 Installation

### From PyPI

```bash
pip install agenttrace
```

### From source

```bash
git clone https://github.com/yasirusman85/AgentTrace.git
cd AgentTrace
pip install -r requirements.txt
```

---

## 🚦 Quick start

### Decorator usage

```python
from agenttrace import trace, tracer

@trace(name="plan_task", agent_id="agent-1", type="decision")
def plan(goal):
    return {"steps": ["research", "write", "review"]}

result = plan("Build a weather agent")
```

### Context manager usage

```python
from agenttrace import trace

with trace(name="fetch_weather", agent_id="agent-1", type="tool_call") as event:
    event["input"] = {"city": "London"}
    data = call_weather_api("London")
    event["output"] = data
```

### Exporting a trace

```python
from agenttrace import tracer

tracer.export_json("trace.json")
tracer.export_html("trace.html")
```

---

## 📊 Timeline output

Each event is a JSON object:

```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "timestamp": 1710000000.123,
    "type": "decision",
    "agent_id": "agent-1",
    "name": "plan_task",
    "input": { "goal": "Build a weather agent" },
    "output": { "steps": ["research", "write", "review"] },
    "duration_ms": 12.45,
    "parent_id": null,
    "metadata": {}
  },
  {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "timestamp": 1710000000.200,
    "type": "tool_call",
    "agent_id": "agent-1",
    "name": "fetch_weather",
    "input": { "city": "London" },
    "output": { "temp": 18, "condition": "cloudy" },
    "duration_ms": 89.1,
    "parent_id": "550e8400-e29b-41d4-a716-446655440000",
    "metadata": {}
  }
]
```

---

## 🔀 Tracing flow

```mermaid
flowchart TD
    A[User request] --> B[Start tracer]
    B --> C{@trace or with trace()}
    C --> D[Record start event]
    D --> E[Execute agent logic]
    E --> F[Record end event + duration]
    F --> G[Append to timeline]
    G --> H{More events?}
    H -- Yes --> C
    H -- No --> I[Export JSON / HTML]
    I --> J[Analyze timeline]
```

---

## 💻 CLI usage

Run a script with tracing enabled:

```bash
agenttrace run my_agent.py
```

Print a timeline summary from a trace file:

```bash
agenttrace timeline trace.json
```

Export a trace to HTML:

```bash
agenttrace export trace.json trace.html
```

---

## 📖 API reference

| API | Signature | Description |
|-----|-----------|-------------|
| `tracer` | `Tracer()` singleton | Global tracer instance, auto-started. |
| `trace` | `trace(name, agent_id, type, parent_id, **metadata)` | Context manager and decorator for recording events. |
| `tracer.start()` | `-> None` | Enable event recording. |
| `tracer.stop()` | `-> None` | Disable event recording. |
| `tracer.record(event)` | `(dict) -> None` | Record a raw event dict (thread-safe). |
| `tracer.get_timeline()` | `-> Timeline` | Return a `Timeline` of all recorded events. |
| `tracer.export_json(path)` | `(str) -> None` | Write all events as JSON to `path`. |
| `tracer.export_html(path)` | `(str) -> None` | Write all events as HTML to `path`. |
| `Timeline.filter_by_type(type)` | `(str) -> Timeline` | Filter events by type. |
| `Timeline.filter_by_agent(agent_id)` | `(str) -> Timeline` | Filter events by agent ID. |
| `Timeline.sort(key, reverse)` | `(str, bool) -> Timeline` | Return a sorted copy. |
| `Timeline.slice(start, end)` | `(int, int) -> Timeline` | Return a sliced copy. |
| `Timeline.stats()` | `-> dict` | Summary stats (counts, avg/max duration). |

---

## 🗺 Roadmap

- [x] Core tracer with thread-safe event recording
- [x] Timeline filtering, sorting, slicing, stats
- [x] JSON and HTML export
- [x] CLI (`run`, `timeline`, `export`)
- [ ] Async agent tracing support (`async with trace()`)
- [ ] OpenTelemetry / LangChain integrations
- [ ] Web UI timeline viewer
- [ ] Distributed tracing across agent swarms

---

## 🤝 Contributing

Contributions are welcome! Please read the contributing guidelines before submitting pull requests.

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

Please follow the [black](https://github.com/psf/black) code style and add tests for new features.

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

Built with ❤️ for the agentic future. <br>
**AgentTrace** — Trace every agent decision, tool call, file change, and execution step in one timeline.
