import unittest

from agenttrace.timeline import Timeline
from agenttrace.tracer import tracer, trace


class TestTracer(unittest.TestCase):
    def setUp(self):
        tracer.start()
        tracer._events.clear()

    def test_record_event(self):
        tracer.record({"type": "tool_call", "agent_id": "a1", "name": "x", "input": {}, "output": {}})
        timeline = tracer.get_timeline()
        self.assertEqual(len(timeline), 1)
        self.assertEqual(timeline[0]["type"], "tool_call")
        self.assertIsNotNone(timeline[0]["id"])
        self.assertIsNotNone(timeline[0]["timestamp"])

    def test_filter_by_type(self):
        tracer.record({"type": "decision", "agent_id": "a1", "name": "d1"})
        tracer.record({"type": "tool_call", "agent_id": "a1", "name": "t1"})
        filtered = tracer.get_timeline().filter_by_type("decision")
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["name"], "d1")

    def test_filter_by_agent(self):
        tracer.record({"type": "execution_step", "agent_id": "a1", "name": "s1"})
        tracer.record({"type": "execution_step", "agent_id": "a2", "name": "s2"})
        filtered = tracer.get_timeline().filter_by_agent("a1")
        self.assertEqual(len(filtered), 1)
        self.assertEqual(filtered[0]["agent_id"], "a1")

    def test_context_manager(self):
        with trace("step", agent_id="a1"):
            pass
        timeline = tracer.get_timeline()
        self.assertEqual(len(timeline), 1)
        self.assertEqual(timeline[0]["name"], "step")
        self.assertIsNotNone(timeline[0]["duration_ms"])

    def test_decorator(self):
        @trace("func", agent_id="a1")
        def myfunc():
            return 42
        result = myfunc()
        self.assertEqual(result, 42)
        timeline = tracer.get_timeline()
        self.assertEqual(len(timeline), 1)
        self.assertEqual(timeline[0]["output"], 42)


if __name__ == "__main__":
    unittest.main()
