"""Tests for Docker container lifecycle."""

from claude_sandbox.container import Container


def test_container_build_and_run(sandbox_image, api_key):
    c = Container(image=sandbox_image)
    c.start(api_key)
    try:
        assert c.is_running

        # Claude Code is installed
        rc, output = c.exec("claude --version")
        assert rc == 0
        assert "Claude Code" in output or "claude" in output.lower()

        # tmux is available
        rc, output = c.exec("tmux -V")
        assert rc == 0

        # python3 is available
        rc, output = c.exec("python3 --version")
        assert rc == 0
    finally:
        c.stop()

    assert not c.is_running


def test_container_exec(container):
    rc, output = container.exec("echo hello")
    assert rc == 0
    assert "hello" in output


def test_container_copy(container, tmp_path):
    # Write a local file
    local_file = tmp_path / "test.txt"
    local_file.write_text("sandbox test content")

    # Copy to container
    container.copy_to(local_file, "/workspace/test.txt")

    # Read it back
    rc, output = container.exec("cat /workspace/test.txt")
    assert rc == 0
    assert "sandbox test content" in output
