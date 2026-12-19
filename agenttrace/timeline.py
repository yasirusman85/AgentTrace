from collections import Counter


class Timeline:
    def __init__(self, events):
        self.events = list(events)

    def filter_by_type(self, type):
        return Timeline([e for e in self.events if e.get("type") == type])

    def filter_by_agent(self, agent_id):
        return Timeline([e for e in self.events if e.get("agent_id") == agent_id])

    def sort(self, key="timestamp", reverse=False):
        return Timeline(sorted(self.events, key=lambda e: e.get(key), reverse=reverse))

    def slice(self, start, end=None):
        return Timeline(self.events[start:end])

    def stats(self):
        types = Counter(e.get("type") for e in self.events)
        agents = Counter(e.get("agent_id") for e in self.events)
        durations = [e.get("duration_ms") for e in self.events if e.get("duration_ms") is not None]
        return {
            "total": len(self.events),
            "by_type": dict(types),
            "by_agent": dict(agents),
            "avg_duration_ms": sum(durations) / len(durations) if durations else 0,
            "max_duration_ms": max(durations) if durations else 0,
        }

    def __len__(self):
        return len(self.events)

    def __iter__(self):
        return iter(self.events)

    def __getitem__(self, index):
        return self.events[index]
