import argparse
import json
import runpy
import sys

from .tracer import Tracer, tracer
from .timeline import Timeline


def _render_html(events):
    rows = []
    for e in events:
        rows.append(
            "<tr>"
            f"<td>{e.get('id','')}</td>"
            f"<td>{e.get('timestamp','')}</td>"
            f"<td>{e.get('type','')}</td>"
            f"<td>{e.get('agent_id','')}</td>"
            f"<td>{e.get('name','')}</td>"
            f"<td>{e.get('duration_ms','')}</td>"
            f"<td>{e.get('parent_id','')}</td>"
            f"<td>{e.get('input','')}</td>"
            f"<td>{e.get('output','')}</td>"
            "</tr>"
        )
    table = "\n".join(rows)
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>AgentTrace Timeline</title>
<style>
body {{ font-family: system-ui, sans-serif; padding: 2rem; background: #0b0c10; color: #c5c6c7; }}
h1 {{ color: #66fcf1; }}
table {{ border-collapse: collapse; width: 100%; margin-top: 1rem; }}
th, td {{ border: 1px solid #1f2833; padding: 0.5rem; text-align: left; }}
th {{ background: #1f2833; color: #66fcf1; }}
tr:nth-child(even) {{ background: #111318; }}
.badge {{ display: inline-block; padding: 0.2rem 0.5rem; border-radius: 0.4rem; font-size: 0.8rem; }}
.decision {{ background: #45a29e; color: #0b0c10; }}
.tool_call {{ background: #66fcf1; color: #0b0c10; }}
.file_change {{ background: #ffd166; color: #0b0c10; }}
.execution_step {{ background: #ef476f; color: #fff; }}
</style>
</head>
<body>
<h1>AgentTrace Timeline</h1>
<p>Total events: {len(events)}</p>
<table>
<thead><tr><th>ID</th><th>Timestamp</th><th>Type</th><th>Agent</th><th>Name</th><th>Duration (ms)</th><th>Parent</th><th>Input</th><th>Output</th></tr></thead>
<tbody>
{table}
</tbody>
</table>
</body>
</html>"""


def cmd_run(args):
    tracer.start()
    try:
        runpy.run_path(args.script, run_name="__main__")
    finally:
        tracer.stop()


def cmd_timeline(args):
    with open(args.trace, "r", encoding="utf-8") as f:
        data = json.load(f)
    timeline = Timeline(data)
    print(json.dumps(timeline.stats(), indent=2))


def cmd_export(args):
    with open(args.trace, "r", encoding="utf-8") as f:
        data = json.load(f)
    html = _render_html(data)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="agenttrace", description="AgentTrace CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run", help="run a python script with tracing enabled")
    p_run.add_argument("script", help="path to the python script")
    p_run.set_defaults(func=cmd_run)

    p_tl = sub.add_parser("timeline", help="print timeline summary from a trace json")
    p_tl.add_argument("trace", help="path to trace.json")
    p_tl.set_defaults(func=cmd_timeline)

    p_ex = sub.add_parser("export", help="export a trace json to HTML")
    p_ex.add_argument("trace", help="path to trace.json")
    p_ex.add_argument("out", help="output html path")
    p_ex.set_defaults(func=cmd_export)

    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
