"""Variable substitution macros for action parameters.

Syntax: {-Variable.name-}  or  {-List.name[0]-}  or  {-Counter.name-}
"""
from __future__ import annotations
import re
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.context import Context

_PATTERN = re.compile(r"\{-(\w+)\.([^\-]+)-\}")


def expand(template: str, ctx: "Context") -> str:
    """Replace all macro tokens in *template* with values from *ctx*."""
    if not isinstance(template, str):
        return template

    def _replace(m: re.Match) -> str:
        kind = m.group(1)
        key = m.group(2)
        if kind == "Variable":
            return str(ctx.get_var(key, ""))
        if kind == "Counter":
            return str(ctx.counters.get(key, 0))
        if kind == "List":
            idx_match = re.match(r"^(.+)\[(\d+)\]$", key)
            if idx_match:
                lst_name = idx_match.group(1)
                idx = int(idx_match.group(2))
                lst = ctx.lists.get(lst_name, [])
                return str(lst[idx]) if idx < len(lst) else ""
            return str(ctx.list_get(key))
        return m.group(0)

    return _PATTERN.sub(_replace, template)
