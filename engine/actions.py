"""Action implementations for the flow engine."""
from __future__ import annotations
import json
import logging
import re
import time
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from engine.context import Context

from engine.macros import expand
from engine.expr import evaluate

logger = logging.getLogger(__name__)


def _p(params: dict, key: str, ctx: "Context", default: Any = "") -> str:
    """Expand macro in a param value."""
    raw = params.get(key, default)
    if isinstance(raw, str):
        return expand(raw, ctx)
    return raw


def action_set_value(params: dict, ctx: "Context") -> str:
    name = _p(params, "variable", ctx)
    value = _p(params, "value", ctx)
    ctx.set_var(name, value)
    logger.debug("SetValue %s = %r", name, value)
    return "success"


def action_if(params: dict, ctx: "Context") -> str:
    condition = params.get("condition", "")
    result = evaluate(condition, ctx)
    logger.debug("If [%s] => %s", condition, result)
    return "true" if result else "false"


def action_regex(params: dict, ctx: "Context") -> str:
    source = _p(params, "source", ctx)
    pattern = params.get("pattern", "")
    target_var = params.get("target_variable", "")
    flags = re.DOTALL | re.IGNORECASE
    m = re.search(pattern, source, flags)
    if m:
        value = m.group(1) if m.lastindex else m.group(0)
        ctx.set_var(target_var, value)
        logger.debug("Regex matched %r -> %r", pattern, value)
        return "success"
    logger.debug("Regex no match %r in %r", pattern, source[:80])
    return "error"


def action_http_get(params: dict, ctx: "Context") -> str:
    url = _p(params, "url", ctx)
    target_var = params.get("response_variable", "")
    session = ctx.http_session
    if session is None:
        logger.warning("HTTP.Get: no session configured, skipping")
        return "error"
    try:
        response = session.get(url)
        if target_var:
            ctx.set_var(target_var, response.text)
        logger.debug("HTTP.Get %s -> %d", url, response.status_code)
        return "success" if response.status_code < 400 else "error"
    except Exception as exc:
        logger.warning("HTTP.Get failed: %s", exc)
        ctx.set_var(target_var, "")
        return "error"


def action_http_post(params: dict, ctx: "Context") -> str:
    url = _p(params, "url", ctx)
    body = _p(params, "body", ctx)
    target_var = params.get("response_variable", "")
    session = ctx.http_session
    if session is None:
        logger.warning("HTTP.Post: no session configured, skipping")
        return "error"
    try:
        headers = {"Content-Type": "application/json"}
        response = session.post(url, data=body, headers=headers)
        if target_var:
            ctx.set_var(target_var, response.text)
        logger.debug("HTTP.Post %s -> %d", url, response.status_code)
        return "success" if response.status_code < 400 else "error"
    except Exception as exc:
        logger.warning("HTTP.Post failed: %s", exc)
        return "error"


def action_json_parse(params: dict, ctx: "Context") -> str:
    source = _p(params, "source", ctx)
    path = params.get("path", "")
    target_var = params.get("target_variable", "")
    try:
        data = json.loads(source)
        parts = [p for p in path.split(".") if p]
        node = data
        for part in parts:
            if isinstance(node, dict):
                node = node[part]
            elif isinstance(node, list):
                node = node[int(part)]
            else:
                raise KeyError(part)
        ctx.set_var(target_var, str(node) if not isinstance(node, (dict, list)) else json.dumps(node))
        return "success"
    except (KeyError, IndexError, json.JSONDecodeError, ValueError) as exc:
        logger.debug("JsonParse failed path=%r: %s", path, exc)
        ctx.set_var(target_var, "")
        return "error"


def action_list_add(params: dict, ctx: "Context") -> str:
    name = _p(params, "list", ctx)
    item = _p(params, "item", ctx)
    ctx.list_add(name, item)
    return "success"


def action_list_get(params: dict, ctx: "Context") -> str:
    name = _p(params, "list", ctx)
    index = int(_p(params, "index", ctx) or "0")
    target_var = params.get("target_variable", "")
    value = ctx.list_get(name, index)
    ctx.set_var(target_var, value)
    return "success"


def action_list_delete(params: dict, ctx: "Context") -> str:
    name = _p(params, "list", ctx)
    index = int(_p(params, "index", ctx) or "0")
    ctx.list_delete(name, index)
    return "success"


def action_pause(params: dict, ctx: "Context") -> str:
    ms = int(_p(params, "ms", ctx) or "0")
    if ms > 0:
        time.sleep(ms / 1000.0)
    return "success"


def action_alert(params: dict, ctx: "Context") -> str:
    message = _p(params, "message", ctx)
    logger.info("[ALERT] %s", message)
    return "success"


def action_increase_counter(params: dict, ctx: "Context") -> str:
    name = _p(params, "counter", ctx)
    amount = int(_p(params, "amount", ctx) or "1")
    ctx.inc_counter(name, amount)
    return "success"


def action_decrease_counter(params: dict, ctx: "Context") -> str:
    name = _p(params, "counter", ctx)
    amount = int(_p(params, "amount", ctx) or "1")
    ctx.dec_counter(name, amount)
    return "success"


def action_db_insert(params: dict, ctx: "Context") -> str:
    """Insert a lead assignment record into SQLite."""
    conn = ctx.db_conn
    if conn is None:
        return "error"
    table = params.get("table", "assignments")
    columns = params.get("columns", [])
    values_spec = params.get("values", {})
    col_vals = {col: expand(values_spec.get(col, ""), ctx) for col in columns}
    placeholders = ", ".join("?" for _ in columns)
    col_names = ", ".join(columns)
    sql = f"INSERT INTO {table} ({col_names}) VALUES ({placeholders})"
    try:
        conn.execute(sql, [col_vals[c] for c in columns])
        conn.commit()
        return "success"
    except Exception as exc:
        logger.warning("DB insert failed: %s", exc)
        return "error"


def action_notify(params: dict, ctx: "Context") -> str:
    """Send notification via injected notifier (mock Telegram)."""
    notifier = getattr(ctx, "notifier", None)
    if notifier is None:
        logger.info("[NOTIFY] %s", _p(params, "message", ctx))
        return "success"
    message = _p(params, "message", ctx)
    channel = _p(params, "channel", ctx)
    return notifier.send(channel, message)


ACTION_REGISTRY: dict[str, Any] = {
    "SetValue": action_set_value,
    "If": action_if,
    "Regex": action_regex,
    "HTTP.Get": action_http_get,
    "HTTP.Post": action_http_post,
    "JsonParse": action_json_parse,
    "List.Add": action_list_add,
    "List.Get": action_list_get,
    "List.Delete": action_list_delete,
    "Pause": action_pause,
    "Alert": action_alert,
    "IncreaseCounter": action_increase_counter,
    "DecreaseCounter": action_decrease_counter,
    "DB.Insert": action_db_insert,
    "Notify": action_notify,
}
