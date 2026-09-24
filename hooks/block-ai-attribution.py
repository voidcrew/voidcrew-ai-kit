"""PreToolUse hook: block shell commands that would publish AI attribution.

Refuses any Bash/PowerShell command whose text contains an assistant session or
share link, a "Generated with <assistant>" footer, or an AI co-author/session
trailer. Voidcrew never allows these in commits, PR bodies, issues or comments:
session links expose private conversations. Exit code 2 blocks the call and
returns the reason to the agent.

Registered in Claude Code's settings.json (see claude-settings-snippet.json).
"""
import json
import re
import sys

ASSISTANTS = r"\b(claude|anthropic|openai|codex|chatgpt|gpt-\d|kimi|moonshot|cursor|copilot|gemini)\b"

PATTERNS = [
    r"claude\.ai/code/",
    r"claude\.ai/share/",
    r"chatgpt\.com/(codex|share|c)/",
    r"generated (with|by) \[?" + ASSISTANTS,
    r"co-authored-by:[^\n]*" + ASSISTANTS,
    r"claude-session:",
    r"noreply@anthropic\.com",
    r"noreply@openai\.com",
]

try:
    payload = json.load(sys.stdin)
except Exception:
    sys.exit(0)

cmd = str((payload.get("tool_input") or {}).get("command", ""))
low = cmd.lower()
hits = [p for p in PATTERNS if re.search(p, low)]
if hits:
    sys.stderr.write(
        "BLOCKED: this command contains AI attribution (an assistant session or "
        "share link, a 'Generated with ...' footer, or an AI co-author/session "
        "trailer). Voidcrew does not allow these in commits, PRs, issues or "
        "comments. Remove every such line and rerun. Matched: " + ", ".join(hits) + "\n"
    )
    sys.exit(2)
sys.exit(0)
