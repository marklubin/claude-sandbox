"""Docker container lifecycle management."""

from __future__ import annotations

import subprocess
import uuid
from pathlib import Path


class Container:
    """Manages a Docker container for Claude Code testing."""

    def __init__(
        self,
        image: str = "claude-sandbox:latest",
        name: str | None = None,
    ):
        self.image = image
        self.name = name or f"claude-sandbox-{uuid.uuid4().hex[:8]}"
        self._running = False

    def build(
        self,
        dockerfile_dir: str | Path | None = None,
        no_cache: bool = False,
    ) -> None:
        """Build the Docker image."""
        context = str(dockerfile_dir or Path(__file__).parents[2])
        cmd = ["docker", "build", "-t", self.image, context]
        if no_cache:
            cmd.insert(2, "--no-cache")
        subprocess.run(cmd, check=True)

    def start(
        self,
        api_key: str,
        env: dict[str, str] | None = None,
        volumes: dict[str, str] | None = None,
    ) -> None:
        """Start the container with ANTHROPIC_API_KEY injected."""
        cmd = [
            "docker", "run", "-d",
            "--name", self.name,
            "-e", f"ANTHROPIC_API_KEY={api_key}",
        ]
        for k, v in (env or {}).items():
            cmd.extend(["-e", f"{k}={v}"])
        for host, container in (volumes or {}).items():
            cmd.extend(["-v", f"{host}:{container}"])
        cmd.append(self.image)
        subprocess.run(cmd, check=True, capture_output=True)
        self._running = True

    def stop(self) -> None:
        """Stop and remove the container."""
        if self._running:
            subprocess.run(
                ["docker", "rm", "-f", self.name],
                capture_output=True,
            )
            self._running = False

    def exec(
        self,
        command: str,
        timeout: float = 30,
    ) -> tuple[int, str]:
        """Run a command inside the container."""
        result = subprocess.run(
            ["docker", "exec", self.name, "bash", "-c", command],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return result.returncode, result.stdout + result.stderr

    def copy_to(self, local_path: str | Path, container_path: str) -> None:
        """Copy a file or directory into the container."""
        subprocess.run(
            ["docker", "cp", str(local_path), f"{self.name}:{container_path}"],
            check=True,
        )

    def copy_from(self, container_path: str, local_path: str | Path) -> None:
        """Copy a file or directory out of the container."""
        subprocess.run(
            ["docker", "cp", f"{self.name}:{container_path}", str(local_path)],
            check=True,
        )

    @property
    def is_running(self) -> bool:
        if not self._running:
            return False
        result = subprocess.run(
            ["docker", "inspect", "-f", "{{.State.Running}}", self.name],
            capture_output=True,
            text=True,
        )
        return result.stdout.strip() == "true"
