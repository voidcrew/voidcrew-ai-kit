"""Merge the kit's Claude Code settings snippet into settings.json, or take it out.

Used by install.ps1 -WithHook (and -Uninstall). Python's json module keeps key
order and round-trips values exactly, which Windows PowerShell 5.1 does not.

    python merge_claude_settings.py --settings <settings.json> --snippet <snippet.json>
        --kit <kit path> [--remove] [--dry-run]

What it changes:
  * adds the PreToolUse entry that runs hooks/block-ai-attribution.py, unless an
    entry running a block-ai-attribution.py hook is already there;
  * sets includeCoAuthoredBy = false and attribution.commit/pr = "".

Before each write it copies settings.json to settings.json.pre-kit-<time>.bak.
The previous values of keys it overwrote go to voidcrew-kit-settings-state.json next
to settings.json, so --remove can put them back. If the kit created settings.json and
it is empty again after --remove, the file is deleted. If settings.json cannot be parsed,
nothing is written and the exit code is 3.
"""
import argparse
import datetime
import json
import os
import shutil
import sys

HOOK_FILE = "block-ai-attribution.py"
STATE_NAME = "voidcrew-kit-settings-state.json"
MISSING = "__voidcrew_kit_missing__"
CREATED_KEY = "__voidcrew_kit_created_file__"


def load_json(path):
    with open(path, encoding="utf-8-sig") as fh:
        text = fh.read()
    if not text.strip():
        return {}
    return json.loads(text)


def write_json(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    os.replace(tmp, path)


def norm(p):
    return os.path.normcase(os.path.normpath(p.replace("/", os.sep)))


def is_our_command(cmd, kit):
    ours = norm(os.path.join(kit, "hooks", HOOK_FILE))
    return ours in norm(cmd.replace('"', " ").strip())


def attribution_hooks(pre):
    for entry in pre:
        if isinstance(entry, dict):
            for h in entry.get("hooks") or []:
                if isinstance(h, dict) and HOOK_FILE in str(h.get("command", "")):
                    yield str(h.get("command", ""))


def install(settings, snippet, kit, previous, changes):
    if settings.get("includeCoAuthoredBy") is not False:
        previous.setdefault("includeCoAuthoredBy", settings.get("includeCoAuthoredBy", MISSING))
        settings["includeCoAuthoredBy"] = False
        changes.append("set includeCoAuthoredBy = false")

    attr = settings.get("attribution", MISSING)
    if not isinstance(attr, dict):
        previous.setdefault("attribution", attr)
        attr = {}
        settings["attribution"] = attr
    for sub in ("commit", "pr"):
        if attr.get(sub) != "":
            previous.setdefault("attribution." + sub, attr.get(sub, MISSING))
            attr[sub] = ""
            changes.append(f'set attribution.{sub} = ""')

    hooks = settings.setdefault("hooks", {})
    if not isinstance(hooks, dict):
        raise ValueError("settings.hooks is not an object")
    pre = hooks.setdefault("PreToolUse", [])
    if not isinstance(pre, list):
        raise ValueError("settings.hooks.PreToolUse is not a list")
    existing = list(attribution_hooks(pre))
    if not existing:
        pre.extend(snippet["hooks"]["PreToolUse"])
        changes.append("added the PreToolUse attribution hook")
    elif not any(is_our_command(c, kit) for c in existing):
        changes.append("note: kept the attribution hook already configured: " + existing[0])


def remove(settings, kit, previous, changes):
    hooks = settings.get("hooks")
    if isinstance(hooks, dict) and isinstance(hooks.get("PreToolUse"), list):
        kept = []
        for entry in hooks["PreToolUse"]:
            if not isinstance(entry, dict):
                kept.append(entry)
                continue
            inner = entry.get("hooks") or []
            left = [h for h in inner
                    if not (isinstance(h, dict) and is_our_command(str(h.get("command", "")), kit))]
            if len(left) != len(inner):
                changes.append("removed the kit's PreToolUse attribution hook")
            if left:
                entry["hooks"] = left
                kept.append(entry)
        if kept:
            hooks["PreToolUse"] = kept
        else:
            del hooks["PreToolUse"]
        if not hooks:
            del settings["hooks"]

    for key, old in previous.items():
        if key.startswith("attribution."):
            sub = key.split(".", 1)[1]
            attr = settings.get("attribution")
            if isinstance(attr, dict):
                if old == MISSING:
                    attr.pop(sub, None)
                else:
                    attr[sub] = old
                changes.append(f"restored attribution.{sub}")
    for key in ("includeCoAuthoredBy", "attribution"):
        if key not in previous:
            continue
        old = previous[key]
        if old == MISSING:
            if key == "attribution" and settings.get("attribution"):
                continue  # something else lives there now; leave it
            if key in settings:
                del settings[key]
                changes.append(f"removed {key}")
        else:
            settings[key] = old
            changes.append(f"restored {key}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--settings", required=True)
    ap.add_argument("--snippet", required=True)
    ap.add_argument("--kit", required=True)
    ap.add_argument("--remove", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    kit = os.path.abspath(a.kit)
    settings_path = os.path.abspath(a.settings)
    state_path = os.path.join(os.path.dirname(settings_path), STATE_NAME)
    exists = os.path.isfile(settings_path)
    try:
        settings = load_json(settings_path) if exists else {}
    except (ValueError, OSError) as err:
        print(f"ERROR: could not parse {settings_path}: {err}. Nothing was changed.")
        return 3
    if not isinstance(settings, dict):
        print(f"ERROR: {settings_path} is not a JSON object. Nothing was changed.")
        return 3

    previous = {}
    if os.path.isfile(state_path):
        try:
            previous = load_json(state_path).get("previous") or {}
        except (ValueError, OSError, AttributeError):
            previous = {}

    changes = []
    try:
        if a.remove:
            if not exists:
                print("settings.json not found; nothing to remove")
                return 0
            remove(settings, kit, previous, changes)
        else:
            with open(a.snippet, encoding="utf-8-sig") as fh:
                text = fh.read().replace("{{KIT}}", kit.replace("\\", "/"))
            if not exists:
                previous.setdefault(CREATED_KEY, True)
            install(settings, json.loads(text), kit, previous, changes)
    except ValueError as err:
        print(f"ERROR: {err}. Nothing was changed.")
        return 3

    for c in changes:
        print(("would: " if a.dry_run and not c.startswith("note:") else "") + c)
    if not [c for c in changes if not c.startswith("note:")]:
        print("settings.json already up to date")
        return 0
    if a.dry_run:
        return 0

    if a.remove and not settings and previous.get(CREATED_KEY):
        # The kit created this file and nothing else was added since: delete it.
        os.remove(settings_path)
        print(f"deleted {settings_path} (the kit had created it)")
        if os.path.isfile(state_path):
            os.remove(state_path)
        return 0

    if exists:
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = f"{settings_path}.pre-kit-{stamp}.bak"
        shutil.copy2(settings_path, backup)
        print(f"backup: {backup}")
    else:
        os.makedirs(os.path.dirname(settings_path), exist_ok=True)
    write_json(settings_path, settings)
    if a.remove:
        if os.path.isfile(state_path):
            os.remove(state_path)
    else:
        write_json(state_path, {"previous": previous})
    return 0


if __name__ == "__main__":
    sys.exit(main())
