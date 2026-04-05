"""Headless mode wrapper for claude -p --bare."""

from __future__ import annotations

import json
import subprocess

from claude_sandbox.container import Container


def run_headless(
    container: Container,
    prompt: str,
    args: str = "",
    timeout: float = 60,
    output_format: str = "json",
) -> dict | str:
    """Run a headless Claude Code command via -p --bare mode.

    Returns parsed JSON if output_format is 'json', raw text otherwise.
    """
    cmd = (
        f"claude -p --bare --output-format {output_format} "
        f"--dangerously-skip-permissions {args} "
        f"'{prompt.replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'"
    )
    rc, output = container.exec(cmd, timeout=timeout)
    if output_format == "json" and output.strip():
        try:
            return json.loads(output)
        except json.JSONDecodeError:
            return {"raw": output, "exit_code": rc}
    return output
