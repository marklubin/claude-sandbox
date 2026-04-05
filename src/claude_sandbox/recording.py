"""Session recording for debugging failed tests."""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path


@dataclass
class RecordingEntry:
    timestamp: float
    action: str  # "send", "capture", "wait_for", "exec"
    input: str
    screen: str
    elapsed: float = 0.0


@dataclass
class RecordingLog:
    entries: list[RecordingEntry] = field(default_factory=list)
    _start_time: float = field(default_factory=time.monotonic, repr=False)
    _last_time: float = field(default_factory=time.monotonic, repr=False)

    def add(self, action: str, input_text: str, screen: str) -> None:
        now = time.monotonic()
        self.entries.append(
            RecordingEntry(
                timestamp=now - self._start_time,
                action=action,
                input=input_text,
                screen=screen,
                elapsed=now - self._last_time,
            )
        )
        self._last_time = now

    def save_json(self, path: str | Path) -> None:
        Path(path).write_text(
            json.dumps([asdict(e) for e in self.entries], indent=2)
        )

    def save_text(self, path: str | Path) -> None:
        lines = []
        for e in self.entries:
            lines.append(f"[{e.timestamp:.1f}s] {e.action}: {e.input}")
            if e.screen.strip():
                for line in e.screen.strip().splitlines():
                    lines.append(f"  | {line}")
            lines.append("")
        Path(path).write_text("\n".join(lines))
