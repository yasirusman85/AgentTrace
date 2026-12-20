<div align="center">

<img src="https://cdn-icons-png.flaticon.com/512/4712/4712059.png" width="80" height="80" alt="AgentTrace logo"/>

# AgentTrace

<pre>
      ___________
     /           \
    |  O    O    |  🔴 REC
    |    ---     |
    |  _________ |
    | /         \|
    | | AGENT    |
    | | TRACE    |
     \___________/
         |  |
         |__|  ✈️ Flight recorder for agents
</pre>

**The black-box flight recorder for AI agents.** Trace every decision, tool call, file change, and execution step — in one ordered timeline.

[![PyPI](https://badge.fury.io/py/agenttrace.svg)](https://badge.fury.io/py/agenttrace)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Stars](https://img.shields.io/github/stars/yasirusman85/AgentTrace?style=social)](https://github.com/yasirusman85/AgentTrace/stargazers)
[![Forks](https://img.shields.io/github/forks/yasirusman85/AgentTrace?style=social)](https://github.com/yasirusman85/AgentTrace/network/members)
[![Issues](https://img.shields.io/github/issues/yasirusman85/AgentTrace)](https://github.com/yasirusman85/AgentTrace/issues)
[![Pull Requests](https://img.shields.io/github/issues-pr/yasirusman85/AgentTrace)](https://github.com/yasirusman85/AgentTrace/pulls)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

</div>

---

## 🎯 You know the problem.

Your agent spins up ten tool calls, writes three files, makes four LLM decisions — and then something breaks. You ask "what happened?" and the agent says nothing. AgentTrace puts a flight recorder inside your agent. Every action, in order, with full context.

---

## 📊 Numbers

- **4 event types** — `decision`, `tool_call`, `file_change`, `execution_step`
- **1 timeline** — every event, ordered, with input, output, duration, and parent link
- **2 exports** — JSON for pipelines, HTML for humans
- **0 configuration** — drop in the decorator, start tracing

---

## ✨ What it does

Modern agentic systems are opaque. A single user request spawns dozens of tool calls, LLM decisions, and filesystem mutations scattered across functions, threads, and async tasks. AgentTrace records every event into a single ordered timeline you can filter, sort, slice, and export — so you never lose track of what your agent actually did.

---

## 🚀 Features

| Feature | What it gives you |
|---------|-------------------|
| 📋 **Unified timeline** | Every agent action as one ordered event stream |
| 🔍 **Filtering** | Filter by event type or agent ID, sort, slice, summarize |
| ⏱️ **Automatic timing** | `duration_ms` on every traced block and call |
| 🧵 **Thread-safe** | Lock-protected recording across threads and async |
| 🌐 **HTML export** | Syntax-highlighted HTML reports via Pygments |
| 📄 **JSON export** | Machine-readable trace dumps for storage and CI |
| 💻 **CLI** | `agenttrace run`, `agenttrace timeline`, `agenttrace export` |
| 🧩 **Decorator & context manager** | `@trace` on functions or `with trace():` around blocks |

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

## ⚡ Quick start

### Decorator

```python
from agenttrace import trace

@trace(name="plan_task", agent_id="agent-1", type="decision")
def plan(goal):
    return {"steps": ["research", "write", "review"]}

plan("Build a weather agent")
```

### Context manager

```python
from agenttrace import trace

with trace(name="fetch_weather", agent_id="agent-1", type="tool_call") as event:
    event["input"] = {"city": "London"}
    data = call_weather_api("London")
    event["output"] = data
```

### Export

```python
from agenttrace import tracer

tracer.export_json("trace.json")
tracer.export_html("trace.html")
```

---

## 📋 Timeline output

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

```bash
# Run a script with tracing enabled
agenttrace run my_agent.py

# Print a timeline summary from a trace file
agenttrace timeline trace.json

# Export a trace to HTML
agenttrace export trace.json trace.html
```

---

## 📖 API reference

| API | Signature | Description |
|-----|-----------|-------------|
| `tracer` | `Tracer()` singleton | Global tracer instance |
| `trace` | `trace(name, agent_id, type, ...)` | Context manager and decorator |
| `tracer.start()` | `-> None` | Enable event recording |
| `tracer.stop()` | `-> None` | Disable event recording |
| `tracer.record(event)` | `(dict) -> None` | Record a raw event dict |
| `tracer.get_timeline()` | `-> Timeline` | Return all recorded events |
| `tracer.export_json(path)` | `(str) -> None` | Write events as JSON |
| `tracer.export_html(path)` | `(str) -> None` | Write events as HTML |
| `Timeline.filter_by_type(type)` | `(str) -> Timeline` | Filter events by type |
| `Timeline.filter_by_agent(agent_id)` | `(str) -> Timeline` | Filter events by agent ID |
| `Timeline.sort(key, reverse)` | `(str, bool) -> Timeline` | Return a sorted copy |
| `Timeline.slice(start, end)` | `(int, int) -> Timeline` | Return a sliced copy |
| `Timeline.stats()` | `-> dict` | Counts, avg/max duration |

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

Contributions are welcome!

1. Fork the repo
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

Please follow the [black](https://github.com/psf/black) code style and add tests for new features.

---

## ❓ FAQ

**Do I need to instrument every function?**
No. Wrap the entry points that matter with `@trace` or `with trace():` and let the recorder handle the rest.

**Is it safe for production?**
Yes. Recording is thread-safe and can be toggled on/off with `tracer.start()` / `tracer.stop()`.

**What formats can I export?**
JSON for pipelines and CI, HTML for human review.

---

## 📄 License

MIT License. See `LICENSE` for details.

---

Built with ❤️ for the agentic future. <br>
**AgentTrace** — Trace every agent decision, tool call, file change, and execution step in one timeline.
