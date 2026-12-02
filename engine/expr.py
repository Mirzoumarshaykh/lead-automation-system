"""Safe condition evaluator for If-action expressions.

Supported forms:
  {-Variable.x-} == "value"
  {-Variable.x-} != ""
  {-Counter.n-} > 2
  {-Variable.x-} contains "substr"
  {-Variable.x-} startswith "prefix"
  not {-Variable.x-}
"""
from __future__ import annotations
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.context import Context

from engine.macros import expand

_OPS = {
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    ">": lambda a, b: _num(a) > _num(b),
    "<": lambda a, b: _num(a) < _num(b),
    ">=": lambda a, b: _num(a) >= _num(b),
    "<=": lambda a, b: _num(a) <= _num(b),
    "contains": lambda a, b: b in a,
    "startswith": lambda a, b: a.startswith(b),
    "endswith": lambda a, b: a.endswith(b),
}


def _num(v: str) -> float:
    try:
        return float(v)
    except (ValueError, TypeError):
        return 0.0


def _strip_quotes(s: str) -> str:
    s = s.strip()
    if (s.startswith('"') and s.endswith('"')) or (s.startswith("'") and s.endswith("'")):
        return s[1:-1]
    return s


def evaluate(expression: str, ctx: "Context") -> bool:
    """Evaluate *expression* against *ctx*, return bool."""
    expr = expand(expression.strip(), ctx)

    if expr.lower().startswith("not "):
        inner = expr[4:].strip()
        return not bool(inner and inner not in ("0", "false", ""))

    for op_str in ("contains", "startswith", "endswith", "==", "!=", ">=", "<=", ">", "<"):
        pattern = rf"^(.+?)\s+{re.escape(op_str)}\s+(.+)$"
        m = re.match(pattern, expr, re.IGNORECASE)
        if m:
            lhs = _strip_quotes(m.group(1))
            rhs = _strip_quotes(m.group(2))
            return _OPS[op_str](lhs, rhs)

    return bool(expr and expr not in ("0", "false", ""))
