"""Backend wrapper for ImageMagick harness."""

import subprocess
from typing import Dict, Any, Optional, List
from ..core.export import ImageMagickExporter, IMResult
from ..core.session import Session


class ExporterBackend:
    """Handles low-level interaction with ImageMagick commands."""

    def __init__(self):
        self.exporter = ImageMagickExporter()

    def run(self, command: str, args: List[str], session: Optional[Session] = None) -> IMResult:
        """
        Execute an ImageMagick command.

        Commands supported:
        - identify <image_path>
        - convert <input> <output> [options]
        - mogrify [options] <image1> [<image2>...]
        - batch-convert <tasks_json>
        - template <action> <name> [command] [variables_json]
        """
        if command == "identify":
            if len(args) < 1:
                return IMResult(0, None, "", "Missing image path", command)
            return self.exporter.identify(args[0])

        elif command == "convert":
            if len(args) < 2:
                return IMResult(0, None, "", "convert requires input and output paths", command)
            input_path = args[0]
            output_path = args[1]
            # Parse additional options from args[2:] if any, simple pass-through
            options = {}
            # options like "resize=100x100" format from CLI could be parsed
            return self.exporter.convert(input_path, output_path, **options)

        elif command == "mogrify":
            # args: first any options, then image paths
            # For simplicity: assume options are passed as separate args; this is a simplified version
            images = args
            return self.exporter.mogrify(images)

        elif command == "batch-convert":
            # Expect a JSON file path containing the tasks list
            if len(args) < 1:
                return IMResult(0, None, "", "Missing tasks JSON file", command)
            tasks_file = args[0]
            try:
                import json
                with open(tasks_file) as f:
                    tasks = json.load(f)
                return self.exporter.batch_convert(tasks)
            except Exception as e:
                return IMResult(0, None, "", f"Failed to read tasks: {e}", command)

        elif command == "template":
            # template <action> <name> [command] [variables_json]
            if len(args) < 2:
                return IMResult(0, None, "", "template requires action and name", command)
            action = args[0]
            name = args[1]
            cmd_str = args[2] if len(args) > 2 else None
            variables = None
            if len(args) > 3:
                try:
                    variables = json.loads(args[3])
                except Exception:
                    pass
            return self.exporter.template(action, name, cmd_str, variables)

        else:
            return IMResult(0, None, "", f"Unknown command: {command}", command)