"""Flow runner: loads a flow JSON and executes it step by step."""
from __future__ import annotations
import json
import logging
from pathlib import Path

from engine.actions import ACTION_REGISTRY
from engine.context import Context

logger = logging.getLogger(__name__)

BAD_END = "BadEnd"


def load_flow(path: str | Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run_flow(flow: dict, ctx: Context) -> str:
    """Execute *flow* using *ctx*. Returns 'success' or 'error'."""
    actions: dict[str, dict] = {a["id"]: a for a in flow.get("actions", [])}
    entry_id: str = flow.get("entry", "")
    if not entry_id or entry_id not in actions:
        logger.error("Flow has no valid entry action")
        return "error"

    current_id = entry_id

    while current_id:
        if current_id == BAD_END:
            logger.warning("Flow reached BadEnd")
            ctx.record_step(BAD_END, "terminal", "bad_end")
            return "error"

        if current_id not in actions:
            logger.error("Unknown action id: %s", current_id)
            return "error"

        visit_count = sum(1 for x in ctx.trace if x["id"] == current_id)
        if visit_count >= 10:
            logger.error("Possible infinite loop at %s", current_id)
            return "error"

        action = actions[current_id]
        a_type: str = action.get("type", "")
        params: dict = action.get("params", {})
        is_not_necessary: bool = action.get("IsNotNecessarily", False)

        handler = ACTION_REGISTRY.get(a_type)
        if handler is None:
            logger.warning("Unknown action type %r at %s", a_type, current_id)
            result = "error"
        else:
            try:
                result = handler(params, ctx)
            except Exception as exc:
                logger.exception("Action %s (%s) raised: %s", current_id, a_type, exc)
                result = "error"

        ctx.record_step(current_id, a_type, result, action.get("label", ""))

        if result == "error" and is_not_necessary:
            result = "success"

        transitions = action.get("transitions", {})
        next_id = transitions.get(result, "")

        if not next_id:
            if result in ("success", "true"):
                next_id = transitions.get("OnSuccess", "")
            else:
                next_id = transitions.get("OnError", "")

        current_id = next_id or ""

    return "success"
