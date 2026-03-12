"""REPL skin for imagemagick harness."""

from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from ..core.session import Session
from .imagemagick_backend import ExporterBackend
import json
import sys


class ImagemagickREPLSkin:
    """Interactive REPL interface for imagemagick harness."""

    def __init__(self, session: Session):
        self.session = session
        self.backend = ExporterBackend()
        self.history_file = Path.home() / ".anygen" / "imagemagick_repl_history"
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        self.pt_session = PromptSession(
            history=FileHistory(str(self.history_file)),
            auto_suggest=AutoSuggestFromHistory(),
        )

    def banner(self) -> str:
        return """\
╔═══════════════════════════════════════════════╗
║   OpenClaw ImageMagick Harness (cli-anything)║
║   CursorControls: Ctrl-R 搜索历史, Ctrl-C 退出║
╚═══════════════════════════════════════════════╝
"""

    def get_prompt(self) -> str:
        return "imagemagick> "

    def handle_command(self, user_input: str) -> str:
        if not user_input.strip():
            return ""
        parts = user_input.strip().split()
        cmd = parts[0]
        args = parts[1:]

        result = self.backend.run(cmd, args, self.session)

        if result.error:
            return f"Error: {result.error}"

        if result.body:
            return result.body

        return "OK"

    def run_loop(self):
        print(self.banner())
        while True:
            try:
                user_input = self.pt_session.prompt(self.get_prompt())
            except KeyboardInterrupt:
                print("\nInterrupted. Use 'exit' or Ctrl-D to quit.")
                continue
            except EOFError:
                print("\nBye.")
                break

            if user_input.lower() in ("exit", "quit"):
                print("Bye.")
                break

            try:
                output = self.handle_command(user_input)
                print(output)
            except Exception as e:
                print(f"Unexpected error: {e}")