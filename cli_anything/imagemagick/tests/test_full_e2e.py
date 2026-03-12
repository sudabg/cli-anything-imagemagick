"""E2E tests for imagemagick harness (real imagemagick calls)."""

import os
import pytest
import subprocess
import json
from cli_anything.imagemagick.utils.imagemagick_backend import ExporterBackend
from cli_anything.imagemagick.core.session import Session


def test_imagemagick_installed():
    """Ensure convert, identify, mogrify are available."""
    for cmd in ("convert", "identify", "mogrify"):
        r = subprocess.run([cmd, "--version"], capture_output=True, text=True, timeout=5)
        assert r.returncode == 0
        assert "ImageMagick" in r.stderr or "ImageMagick" in r.stdout


def test_backend_identify_version():
    backend = ExporterBackend()
    result = backend.run("identify", ["--version"], Session())
    # Identify returns non-zero for --version, but should not error
    assert result is not None
    assert result.command.startswith("identify")


def test_backend_convert_version():
    backend = ExporterBackend()
    result = backend.run("convert", ["--version"], Session())
    assert result is not None
    assert result.command.startswith("convert")
    # Convert returns exit code 0 and prints version to stderr
    assert result.status_code == 0 or "ImageMagick" in (result.body + result.error or "")


def test_batch_convert_template():
    """Test the batch-convert command with an empty tasks list."""
    import tempfile
    import json
    backend = ExporterBackend()
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump([], f)
        tmp_path = f.name
    try:
        result = backend.run("batch-convert", [tmp_path], Session())
        assert result is not None
        # On empty tasks, should succeed with metadata indicating 0 total
        assert result.metadata is not None
        assert result.metadata["total"] == 0
    finally:
        os.unlink(tmp_path)