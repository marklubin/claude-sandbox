"""tmux session management for TTY orchestration."""

from __future__ import annotations

import re
import shlex
import time

from claude_sandbox.container import Container


class TmuxSession:
    """Controls a tmux session inside a Docker container."""

    def __init__(
        self,
        container: Container,
        session_name: str = "claude",
    ):
        self.container = container
        self.session_name = session_name

    def start(self, command: str = "claude") -> None:
        """Start a detached tmux session running the given command."""
        escaped = command.replace("'", "'\\''")
        self.container.exec(
            f"tmux new-session -d -s {self.session_name} '{escaped}'"
        )

    def send(self, text: str, enter: bool = True) -> None:
        """Send keystrokes to the tmux pane."""
        escaped = text.replace("'", "'\\''")
        keys = f"'{escaped}'"
        if enter:
            keys += " Enter"
        self.container.exec(
            f"tmux send-keys -t {self.session_name} {keys}"
        )

    def send_key(self, key: str) -> None:
        """Send a special key (e.g., 'C-c', 'Escape', 'Enter')."""
        self.container.exec(
            f"tmux send-keys -t {self.session_name} {key}"
        )

    def capture(self) -> str:
        """Capture the current visible pane content as plain text."""
        _, output = self.container.exec(
            f"tmux capture-pane -t {self.session_name} -p"
        )
        return output

    def capture_scrollback(self, lines: int = 500) -> str:
        """Capture scrollback buffer."""
        _, output = self.container.exec(
            f"tmux capture-pane -t {self.session_name} -p -S -{lines}"
        )
        return output

    def wait_for(
        self,
        pattern: str,
        timeout: float = 30,
        poll_interval: float = 0.5,
    ) -> str:
        """Poll capture() until pattern matches or timeout."""
        deadline = time.monotonic() + timeout
        compiled = re.compile(pattern, re.IGNORECASE | re.MULTILINE)
        screen = ""
        while time.monotonic() < deadline:
            screen = self.capture()
            if compiled.search(screen):
                return screen
            time.sleep(poll_interval)
        raise TimeoutError(
            f"Pattern {pattern!r} not found within {timeout}s.\n"
            f"Last screen:\n{screen}"
        )

    def wait_for_prompt(self, timeout: float = 30) -> str:
        """Wait for Claude Code to be ready for input."""
        from claude_sandbox.patterns import PROMPT_READY
        return self.wait_for(PROMPT_READY, timeout=timeout)

    def kill(self) -> None:
        """Kill the tmux session."""
        self.container.exec(
            f"tmux kill-session -t {self.session_name} 2>/dev/null || true"
        )
