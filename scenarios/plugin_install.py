"""Synix plugin install scenario — run standalone."""

from claude_sandbox import Sandbox


def run():
    """Run the full plugin install scenario."""
    with Sandbox() as sb:
        print("=== Adding synix marketplace ===")
        output = sb.marketplace_add("https://github.com/marklubin/synix")
        print(output)

        print("\n=== Installing synix plugin ===")
        output = sb.plugin_install(
            "synix@synix",
            scope="user",
            config={"server_url": "http://salinas:8200"},
        )
        print(output)

        print("\n=== Launching interactive session ===")
        sb.launch_interactive()
        import time
        time.sleep(3)

        print("\n=== Reloading plugins ===")
        output = sb.reload_plugins()
        print(output)

        print("\n=== Running doctor ===")
        output = sb.doctor()
        print(output)

        print("\n=== Saving recording ===")
        sb.save_recording("recording.txt")
        print("Done. See recording.txt for full transcript.")


if __name__ == "__main__":
    run()
