"""Tests for the macro expansion module."""
from engine.context import Context
from engine.macros import expand


def test_variable_substitution():
    ctx = Context()
    ctx.set_var("name", "ACME")
    assert expand("Company: {-Variable.name-}", ctx) == "Company: ACME"


def test_missing_variable_returns_empty():
    ctx = Context()
    assert expand("{-Variable.missing-}", ctx) == ""


def test_counter_substitution():
    ctx = Context()
    ctx.inc_counter("retries", 3)
    assert expand("retries={-Counter.retries-}", ctx) == "retries=3"


def test_no_macro_unchanged():
    ctx = Context()
    assert expand("plain text", ctx) == "plain text"


def test_list_substitution():
    ctx = Context()
    ctx.list_add("items", "alpha")
    ctx.list_add("items", "beta")
    assert expand("{-List.items[1]-}", ctx) == "beta"
