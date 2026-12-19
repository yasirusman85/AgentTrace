import json
import threading
import time
import uuid
from functools import wraps

from .timeline import Timeline


class Tracer:
    def __init__(self):
        self._lock = threading.Lock()
        self._events = []
        self._running = False

    def start(self):
        with self._lock:
            self._running = True

    def stop(self):
        with self._lock:
            self._running = False

    def record(self, event):
        with self._lock:
            if not self._running:
                return
            event.setdefault("id", str(uuid.uuid4()))
            event.setdefault("timestamp", time.time())
            self._events.append(event)

    def get_timeline(self):
        with self._lock:
            return Timeline(list(self._events))

    def export_json(self, path):
        with self._lock:
            data = list(self._events)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)

    def export_html(self, path):
        try:
            from pygments import highlight
            from pygments.formatters import HtmlFormatter
            from pygments.lexers import JsonLexer
        except ImportError:
            highlight = None
        with self._lock:
            data = list(self._events)
        json_text = json.dumps(data, indent=2, default=str)
        if highlight is not None:
            formatted = highlight(json_text, JsonLexer(), HtmlFormatter(full=True, style="monokai"))
        else:
            formatted = "<pre>" + json_text + "</pre>"
        with open(path, "w", encoding="utf-8") as f:
            f.write(formatted)


class trace:
    def __init__(self, name, agent_id=None, type="execution_step", parent_id=None, **metadata):
        self.name = name
        self.agent_id = agent_id
        self.type = type
        self.parent_id = parent_id
        self.metadata = metadata
        self._event = None
        self._start = None

    def __enter__(self):
        self._start = time.perf_counter()
        self._event = {
            "id": str(uuid.uuid4()),
            "timestamp": time.time(),
            "type": self.type,
            "agent_id": self.agent_id,
            "name": self.name,
            "input": None,
            "output": None,
            "duration_ms": None,
            "parent_id": self.parent_id,
            "metadata": self.metadata,
        }
        tracer.record(self._event)
        return self._event

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self._event is not None and self._start is not None:
            self._event["duration_ms"] = (time.perf_counter() - self._start) * 1000
            if exc_type is not None:
                self._event["output"] = {"error": str(exc_val)}
        return False

    def __call__(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            with self:
                self._event["input"] = {"args": args, "kwargs": kwargs}
                try:
                    result = func(*args, **kwargs)
                    self._event["output"] = result
                    return result
                except Exception as exc:
                    self._event["output"] = {"error": str(exc)}
                    raise
        return wrapper


tracer = Tracer()
tracer.start()
