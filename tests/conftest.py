"""Shared fixtures for claude-sandbox tests."""

import os
from pathlib import Path

import pytest

from claude_sandbox.container import Container
from claude_sandbox.sandbox import Sandbox


@pytest.fixture(scope="session")
def sandbox_image():
    """Build the sandbox Docker image once per test session."""
    container = Container()
    container.build(dockerfile_dir=Path(__file__).parents[1])
    return container.image


@pytest.fixture
def api_key():
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        pytest.skip("ANTHROPIC_API_KEY required")
    return key


@pytest.fixture
def container(sandbox_image, api_key):
    """Fresh container for each test."""
    c = Container(image=sandbox_image)
    c.start(api_key)
    yield c
    c.stop()


@pytest.fixture
def sandbox(sandbox_image, api_key, tmp_path):
    """Fresh sandbox for each test."""
    sb = Sandbox(api_key=api_key, image=sandbox_image)
    sb.start()
    yield sb
    sb.save_recording(tmp_path / "recording.txt")
    sb.stop()
