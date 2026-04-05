"""Regex patterns for Claude Code output states.

Calibrated against Claude Code v2.1.92 interactive output.
Note: TERM=dumb/NO_COLOR=1 don't fully suppress rich output in interactive mode.
"""

# Claude Code prompt — ready for input (the > at start of input line)
PROMPT_READY = r"^❯\s*$"

# First-run wizard screens
WIZARD_THEME = r"Choose the text style"
WIZARD_API_KEY = r"Do you want to use this API key"
WIZARD_LOGIN_METHOD = r"Select login method"
WIZARD_SECURITY = r"Press Enter to continue"
WIZARD_TRUST = r"Yes, I trust this folder"

# Plugin operations
PLUGIN_INSTALLED = r"(?:[Ii]nstalled)"
PLUGIN_RELOADED = r"(?:[Rr]eloaded)"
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

# Welcome screen (past wizard, at main UI)
WELCOME = r"Welcome back"
