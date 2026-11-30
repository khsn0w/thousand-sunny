"""Register or remove the Thousand Sunny activity hook in Claude Code's settings (~/.claude/settings.json).

  python3 tools/claude_hooks.py add       register the hook for every event it listens to
  python3 tools/claude_hooks.py remove    take out every Thousand Sunny entry, leave the rest as it was

Idempotent: adding twice registers once. The settings are backed up next to the file before a change.
"""
import json
import os
import shutil
import sys

SETTINGS = os.path.expanduser(os.environ.get("CLAUDE_SETTINGS", "~/.claude/settings.json"))
MARK = "sunny-activity.py"
COMMAND = 'python3 "$HOME/.claude/hooks/sunny-activity.py" 2>/dev/null || true'
EVENTS = ["SessionStart", "UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure",
          "PreCompact", "SubagentStart", "SubagentStop", "Stop", "SessionEnd"]


def ours(group):
    return any(MARK in h.get("command", "") for h in group.get("hooks", []))


def without_ours(hooks):
    kept = {}
    for event, groups in hooks.items():
        rest = [g for g in groups if not ours(g)]
        if rest:
            kept[event] = rest
    return kept


def with_ours(hooks):
    out = without_ours(hooks)
    for event in EVENTS:
        out.setdefault(event, []).append({"hooks": [{"type": "command", "command": COMMAND, "timeout": 5}]})
    return out


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else ""
    if action not in ("add", "remove"):
        sys.exit(__doc__)
    settings = {}
    if os.path.exists(SETTINGS):
        with open(SETTINGS) as f:
            settings = json.load(f)
    hooks = settings.get("hooks", {})
    new = with_ours(hooks) if action == "add" else without_ours(hooks)
    if new == hooks:
        print(f"Claude Code hook already {'registered' if action == 'add' else 'absent'}: {SETTINGS}")
        return
    if os.path.exists(SETTINGS):
        shutil.copy2(SETTINGS, SETTINGS + ".before-thousand-sunny")
    if new:
        settings["hooks"] = new
    else:
        settings.pop("hooks", None)
    os.makedirs(os.path.dirname(SETTINGS), exist_ok=True)
    tmp = SETTINGS + ".tmp"
    with open(tmp, "w") as f:
        json.dump(settings, f, indent=2)
        f.write("\n")
    os.replace(tmp, SETTINGS)
    print(f"Claude Code hook {'registered' if action == 'add' else 'removed'}: {SETTINGS}")


if __name__ == "__main__":
    main()
