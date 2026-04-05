"""Regex patterns for Claude Code output states.

These patterns are calibrated for TERM=dumb / NO_COLOR=1 output.
They may need adjustment based on Claude Code version.
"""

# Claude Code is ready for input
PROMPT_READY = r"^>"

# Plugin operations
PLUGIN_INSTALLED = r"(?:installed|Installed)"
PLUGIN_RELOADED = r"(?:[Rr]eloaded:?\s+\d+\s+plugin)"
MARKETPLACE_ADDED = r"(?:added marketplace|Successfully added)"

# userConfig prompt during plugin install
USERCONFIG_PROMPT = r"(?:Enter|enter|value for|Server URL)"

# Error detection
ERROR_PATTERN = r"(?:Error|error|ERR!|failed|Failed)"
HOOK_ERROR = r"hook error"

# Doctor output
DOCTOR_COMPLETE = r"(?:Diagnostics|Plugin Errors|No errors)"

# MCP connection
MCP_CONNECTED = r"(?:connected|Connected)"

# Session lifecycle
SESSION_START = r"(?:SessionStart|session.start)"
STOP_HOOK = r"(?:stop hook|Stop hook)"
