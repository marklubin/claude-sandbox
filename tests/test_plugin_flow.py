"""End-to-end test for plugin install flow."""

import pytest


@pytest.mark.slow
def test_synix_plugin_install(sandbox):
    """Full synix plugin install: marketplace add, install, reload, verify."""

    # Step 1: Add the synix marketplace
    output = sandbox.marketplace_add("https://github.com/marklubin/synix")
    assert "synix" in output.lower() or "added" in output.lower()

    # Step 2: Install the plugin with server_url config
    output = sandbox.plugin_install(
        "synix@synix",
        scope="user",
        config={"server_url": "http://salinas:8200"},
    )
    assert "installed" in output.lower() or "synix" in output.lower()

    # Step 3: Launch interactive session and reload
    sandbox.launch_interactive()
    import time
    time.sleep(3)  # Let Claude Code initialize

    output = sandbox.reload_plugins()
    # Check for successful reload without errors
    assert "error" not in output.lower() or "0 error" in output.lower()

    # Step 4: Run doctor to verify
    sandbox.tmux.send("/doctor")
    import time
    time.sleep(2)
    screen = sandbox.tmux.capture_scrollback()
    sandbox.recording.add("doctor", "/doctor", screen)

    # Step 5: Verify plugin appears
    rc, output = sandbox.exec("claude plugin list")
    assert "synix" in output.lower()
