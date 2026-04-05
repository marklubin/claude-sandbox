"""Claude Sandbox — Docker-based test harness for Claude Code."""

__version__ = "0.1.0"

from claude_sandbox.container import Container
from claude_sandbox.sandbox import Sandbox

__all__ = ["Container", "Sandbox"]
