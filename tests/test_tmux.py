"""Tests for tmux TTY orchestration."""

from claude_sandbox.tmux import TmuxSession


def test_tmux_send_and_capture(container):
    session = TmuxSession(container, session_name="test")
    session.start("bash")

    # Wait for bash prompt
    session.wait_for(r"\$", timeout=5)

    # Send a command
    session.send("echo SANDBOX_WORKS")

    # Capture output
    screen = session.wait_for("SANDBOX_WORKS", timeout=5)
    assert "SANDBOX_WORKS" in screen

    session.kill()


def test_tmux_wait_for_timeout(container):
    session = TmuxSession(container, session_name="test-timeout")
    session.start("bash")

    import pytest
    with pytest.raises(TimeoutError, match="not found"):
        session.wait_for("THIS_WILL_NEVER_APPEAR", timeout=2)

    session.kill()
