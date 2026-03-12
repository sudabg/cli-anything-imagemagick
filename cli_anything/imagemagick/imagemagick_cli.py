"""Main CLI entry point for imagemagick harness."""

import json
import sys
from pathlib import Path
from typing import Optional, List

import click
from .core import Session, CommandRecord
from .utils.repl_skin import ImagemagickREPLSkin
from .utils.imagemagick_backend import ExporterBackend
from .core.export import IMResult


@click.group(invoke_without_command=True)
@click.pass_context
def main(ctx):
    """ImageMagick harness - convert, identify, mogrify with session management."""
    session = Session()
    ctx.ensure_object(dict)
    ctx.obj["session"] = session
    ctx.obj["backend"] = ExporterBackend()

    if ctx.invoked_subcommand is None:
        # No subcommand provided -> enter REPL
        repl = ImagemagickREPLSkin(session)
        repl.run_loop()


@main.command()
@click.pass_context
def undo(ctx):
    """Undo last command."""
    session: Session = ctx.obj["session"]
    rec = session.undo()
    if rec:
        click.echo("Undid last command.")
    else:
        click.echo("Nothing to undo.")


@main.command()
@click.pass_context
def redo(ctx):
    """Redo last undone command."""
    session: Session = ctx.obj["session"]
    rec = session.redo()
    if rec:
        click.echo("Redid command.")
    else:
        click.echo("Nothing to redo.")


@main.command()
@click.option("--file", type=click.Path(), default=".anygen-session.json", help="Session file path")
@click.pass_context
def session_save(ctx, file):
    """Save session state to a file."""
    session: Session = ctx.obj["session"]
    session.save(file)
    click.echo(f"Session saved to {file}")


@main.command()
@click.option("--file", type=click.Path(exists=True), default=".anygen-session.json", help="Session file path")
@click.pass_context
def session_load(ctx, file):
    """Load session state from a file."""
    session: Session = ctx.obj["session"]
    session.load(file)
    click.echo(f"Session loaded from {file}")


@main.command()
@click.option("--json", "json_output", is_flag=True, help="Structured JSON output")
@click.argument("subcommand")
@click.argument("args", nargs=-1)
@click.pass_context
def run(ctx, json_output, subcommand, args):
    """Run a single command (identify, convert, mogrify, batch-convert, template)."""
    session: Session = ctx.obj["session"]
    backend: ExporterBackend = ctx.obj["backend"]

    result = backend.run(subcommand, list(args), session)

    if result.error:
        if json_output:
            click.echo(json.dumps(result.to_dict(json_output=True), ensure_ascii=False))
        else:
            click.echo(f"Error: {result.error}", err=True)
        sys.exit(1)

    if json_output:
        click.echo(json.dumps(result.to_dict(json_output=True), ensure_ascii=False))
    else:
        if result.body:
            click.echo(result.body)


if __name__ == "__main__":
    main()