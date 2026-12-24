import sys
from unittest.mock import Mock
import pytest
from shellens.execution.executor import Executor


def test_noninteractive_denied(monkeypatch):
    monkeypatch.setattr(sys, "stdin", None)
    with pytest.raises(PermissionError):
        Executor().run("print(1)", {})


def test_prompt_is_opt_in(monkeypatch):
    stream = Mock()
    stream.isatty.return_value = True
    monkeypatch.setattr(sys, "stdin", stream)
    state = {"value": 0}
    monkeypatch.setattr("builtins.input", lambda prompt: "")
    with pytest.raises(PermissionError):
        Executor().run("value = 4", state)
    assert state["value"] == 0
    monkeypatch.setattr("builtins.input", lambda prompt: "RUN")
    assert Executor().run("print(4)", state) == "4\n"
