"""Core tests for imagemagick harness."""

import pytest
from cli_anything.imagemagick.core import Session, CommandRecord
import tempfile
import os


def test_session_undo_redo():
    s = Session()
    s.execute("test", ["arg"])
    assert len(s.history) == 1
    undo = s.undo()
    assert undo is not None
    assert len(s.undo_stack) == 0
    assert len(s.redo_stack) == 1
    redo = s.redo()
    assert redo is not None
    assert len(s.undo_stack) == 1
    assert len(s.redo_stack) == 0


def test_session_save_load():
    s = Session()
    s.execute("cmd", ["a", "b"], result={"ok": True})
    with tempfile.NamedTemporaryFile(mode="w", delete=False) as f:
        path = f.name
    try:
        s.save(path)
        s2 = Session()
        s2.load(path)
        assert len(s2.history) == 1
        assert s2.history[0].command == "cmd"
        assert s2.history[0].result == {"ok": True}
    finally:
        os.unlink(path)