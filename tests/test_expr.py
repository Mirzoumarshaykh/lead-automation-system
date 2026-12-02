"""Tests for the expression evaluator."""
from engine.context import Context
from engine.expr import evaluate


def test_eq_true():
    ctx = Context()
    ctx.set_var("x", "hello")
    assert evaluate('{-Variable.x-} == "hello"', ctx) is True


def test_eq_false():
    ctx = Context()
    ctx.set_var("x", "world")
    assert evaluate('{-Variable.x-} == "hello"', ctx) is False


def test_ne_empty():
    ctx = Context()
    ctx.set_var("x", "value")
    assert evaluate('{-Variable.x-} != ""', ctx) is True


def test_contains():
    ctx = Context()
    ctx.set_var("body", "ACME LLC is interested")
    assert evaluate('{-Variable.body-} contains "ACME"', ctx) is True


def test_gt_counter():
    ctx = Context()
    ctx.inc_counter("retries", 3)
    assert evaluate('{-Counter.retries-} > 2', ctx) is True


def test_not_empty():
    ctx = Context()
    ctx.set_var("x", "")
    assert evaluate('not {-Variable.x-}', ctx) is True
