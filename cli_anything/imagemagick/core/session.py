"""Session management for imagemagick harness."""

import json
from typing import List, Optional, Any
from dataclasses import dataclass, asdict, field
from pathlib import Path


@dataclass
class CommandRecord:
    """Represents a single executed command."""
    command: str
    args: List[str]
    result: Optional[Any] = None
    metadata: Optional[dict] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)


class Session:
    """Manages command history with undo/redo support."""

    def __init__(self, session_file: Optional[str] = None):
        self.history: List[CommandRecord] = []
        self.undo_stack: List[CommandRecord] = []
        self.redo_stack: List[CommandRecord] = []
        self.current_project: Optional[str] = None
        if session_file:
            self.load(session_file)

    def execute(self, command: str, args: List[str], result: Any = None) -> CommandRecord:
        """Execute and record a command."""
        record = CommandRecord(command=command, args=args, result=result)
        self.history.append(record)
        self.undo_stack.append(record)
        self.redo_stack.clear()
        return record

    def undo(self) -> Optional[CommandRecord]:
        """Undo last command (pop from undo_stack, push to redo_stack)."""
        if not self.undo_stack:
            return None
        self.redo_stack.append(self.undo_stack.pop())
        return self.redo_stack[-1] if self.redo_stack else None

    def redo(self) -> Optional[CommandRecord]:
        """Redo last undone command (pop from redo_stack, push to undo_stack)."""
        if not self.redo_stack:
            return None
        self.undo_stack.append(self.redo_stack.pop())
        return self.undo_stack[-1] if self.undo_stack else None

    def clear(self):
        """Clear session state."""
        self.history.clear()
        self.undo_stack.clear()
        self.redo_stack.clear()
        self.current_project = None

    def save(self, path: str):
        """Save session to JSON file."""
        data = {
            "history": [r.to_dict() for r in self.history],
            "current_project": self.current_project
        }
        Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False))

    def load(self, path: str):
        """Load session from JSON file."""
        data = json.loads(Path(path).read_text())
        self.history = [CommandRecord(**r) for r in data.get("history", [])]
        self.current_project = data.get("current_project")
        self.undo_stack.clear()
        self.redo_stack.clear()