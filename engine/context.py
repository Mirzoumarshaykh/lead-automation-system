"""Execution context for a single flow run."""
from __future__ import annotations
import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Context:
    """Holds all mutable state during a flow run."""

    variables: dict[str, Any] = field(default_factory=dict)
    lists: dict[str, list[Any]] = field(default_factory=dict)
    counters: dict[str, int] = field(default_factory=dict)
    last_action_id: str = ""
    http_session: Any = None
    db_conn: Any = None
    trace: list[dict] = field(default_factory=list)
    start_time: float = field(default_factory=time.time)

    def set_var(self, name: str, value: Any) -> None:
        self.variables[name] = value

    def get_var(self, name: str, default: Any = "") -> Any:
        return self.variables.get(name, default)

    def inc_counter(self, name: str, amount: int = 1) -> int:
        self.counters[name] = self.counters.get(name, 0) + amount
        return self.counters[name]

    def dec_counter(self, name: str, amount: int = 1) -> int:
        self.counters[name] = self.counters.get(name, 0) - amount
        return self.counters[name]

    def list_add(self, name: str, item: Any) -> None:
        self.lists.setdefault(name, []).append(item)

    def list_get(self, name: str, index: int = 0) -> Any:
        lst = self.lists.get(name, [])
        if not lst:
            return ""
        return lst[index % len(lst)]

    def list_delete(self, name: str, index: int) -> None:
        lst = self.lists.get(name, [])
        if 0 <= index < len(lst):
            lst.pop(index)

    def record_step(self, action_id: str, action_type: str, result: str, detail: str = "") -> None:
        self.last_action_id = action_id
        self.trace.append({"id": action_id, "type": action_type, "result": result, "detail": detail})
