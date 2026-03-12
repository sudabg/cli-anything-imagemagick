"""Export/rendering pipeline for imagemagick harness."""

import os
import subprocess
import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass


@dataclass
class IMResult:
    """Structured result from ImageMagick command execution."""
    status_code: int
    headers: Optional[Dict[str, str]]  # Not used, kept for compatibility
    body: str
    error: Optional[str] = None
    command: str = ""
    metadata: Optional[Dict[str, Any]] = None

    def to_dict(self, json_output: bool = False) -> Dict[str, Any]:
        result = {
            "status": "success" if self.error is None else "error",
            "status_code": self.status_code,
            "body": self.body,
        }
        if self.error:
            result["error"] = self.error
        if json_output:
            result["command"] = self.command
        if self.metadata:
            result["metadata"] = self.metadata
        return result


class ImageMagickExporter:
    """Handles ImageMagick command execution."""

    def __init__(self, convert_cmd: str = "convert", identify_cmd: str = "identify", mogrify_cmd: str = "mogrify"):
        self.convert_cmd = convert_cmd
        self.identify_cmd = identify_cmd
        self.mogrify_cmd = mogrify_cmd

    def _run_command(self, cmd: List[str]) -> IMResult:
        """Run a command and return structured result."""
        try:
            completed = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
            )
            return IMResult(
                status_code=completed.returncode,
                headers=None,
                body=completed.stdout,
                error=completed.stderr if completed.returncode != 0 else None,
                command=" ".join(cmd),
            )
        except subprocess.TimeoutExpired:
            return IMResult(0, None, "", "Command timed out", " ".join(cmd))
        except FileNotFoundError:
            return IMResult(0, None, "", f"Command not found: {cmd[0]}", " ".join(cmd))

    def identify(self, image_path: str) -> IMResult:
        """Get image information."""
        args = [self.identify_cmd, "-verbose", image_path]
        return self._run_command(args)

    def convert(self, input_path: str, output_path: str, **options) -> IMResult:
        """
        Convert/transform an image.

        Options examples:
        - resize="100x100"
        - format="png"
        - quality=85
        """
        args = [self.convert_cmd, input_path]
        for key, value in options.items():
            if value is True:
                args.append(f"-{key}")
            elif value is False:
                continue
            else:
                args.append(f"-{key} {value}")
        args.append(output_path)
        return self._run_command(args)

    def mogrify(self, images: List[str], output_dir: Optional[str] = None, **options) -> IMResult:
        """
        Batch modify images in place or to output directory.

        Args:
            images: list of image paths
            output_dir: if provided, write modified images here (requires -path)
            **options: same as convert (resize, quality, format, etc.)
        """
        args = [self.mogrify_cmd]
        for key, value in options.items():
            if value is True:
                args.append(f"-{key}")
            elif value is False:
                continue
            else:
                args.append(f"-{key} {value}")
        if output_dir:
            args.extend(["-path", output_dir])
        args.extend(images)
        return self._run_command(args)

    def batch_convert(self, tasks: List[Dict[str, Any]]) -> IMResult:
        """
        Batch convert/transform multiple images.

        tasks: [
            {"input": "a.png", "output": "a.jpg", "resize": "200x200"},
            {"input": "b.jpg", "output": "b.webp", "quality": 80},
        ]
        """
        results = []
        success = 0
        failed = 0

        for idx, t in enumerate(tasks):
            inp = t.get("input")
            out = t.get("output")
            opts = {k: v for k, v in t.items() if k not in ("input", "output")}

            if not inp or not out:
                results.append({
                    "index": idx,
                    "status": "error",
                    "error": "Missing input or output",
                    "input": inp,
                    "output": out
                })
                failed += 1
                continue

            result = self.convert(inp, out, **opts)
            results.append({
                "index": idx,
                "status": "success" if result.error is None else "error",
                "input": inp,
                "output": out,
                "error": result.error,
                "command": result.command
            })
            if result.error is None:
                success += 1
            else:
                failed += 1

        return IMResult(
            status_code=200 if failed == 0 else 0,
            headers=None,
            body="",
            error=None if failed == 0 else f"{failed} of {len(tasks)} conversions failed",
            command=f"batch_convert {len(tasks)} items",
            metadata={
                "total": len(tasks),
                "success_count": success,
                "failed_count": failed,
                "results": results
            }
        )

    def template(self, action: str, name: str, command: Optional[str] = None,
                 variables: Optional[Dict[str, str]] = None) -> IMResult:
        """
        Manage and execute imagemagick command templates.

        Stores in ~/.anygen/imagemagick_templates.json
        """
        import json
        from pathlib import Path

        template_dir = Path.home() / ".anygen"
        template_dir.mkdir(exist_ok=True)
        template_file = template_dir / "imagemagick_templates.json"

        templates = {}
        if template_file.exists():
            try:
                with open(template_file, "r") as f:
                    templates = json.load(f)
            except Exception:
                templates = {}

        if action == "save":
            if not command:
                return IMResult(0, None, "", "Missing 'command' for save", "")
            templates[name] = command
            try:
                with open(template_file, "w") as f:
                    json.dump(templates, f, indent=2)
                return IMResult(200, None, f"Template '{name}' saved", None, "")
            except Exception as e:
                return IMResult(0, None, "", f"Failed to save template: {e}", "")

        elif action == "load":
            if name not in templates:
                return IMResult(0, None, "", f"Template '{name}' not found", "")
            return IMResult(200, None, json.dumps({"template": templates[name]}), None, "")

        elif action == "run":
            if name not in templates:
                return IMResult(0, None, "", f"Template '{name}' not found", "")
            tmpl = templates[name]
            if variables:
                for key, val in variables.items():
                    tmpl = tmpl.replace(f"${key}", val).replace(f"${{{key}}}", val)
            # Parse: "convert input output [options]" or "identify image" or "mogrify [options] images..."
            parts = tmpl.strip().split()
            if len(parts) < 2:
                return IMResult(0, None, "", f"Invalid template format: {tmpl}", "")
            cmd_name = parts[0].lower()
            args = parts[1:]

            try:
                if cmd_name == "identify":
                    image = args[0]
                    result = self.identify(image)
                elif cmd_name == "convert":
                    # convert <input> <output> [options]
                    if len(args) < 2:
                        return IMResult(0, None, "", "convert requires input and output", "")
                    input_path = args[0]
                    output_path = args[1]
                    # Additional args as options (simplified)
                    result = self.convert(input_path, output_path)
                elif cmd_name == "mogrify":
                    # mogrify [options] images...
                    images = args
                    result = self.mogrify(images)
                else:
                    return IMResult(0, None, "", f"Unsupported command in template: {cmd_name}", "")
                return IMResult(
                    result.status_code,
                    result.headers,
                    result.body,
                    result.error,
                    result.command
                )
            except Exception as e:
                return IMResult(0, None, "", f"Template execution error: {e}", "")
        else:
            return IMResult(0, None, "", f"Unknown action: {action}", "")