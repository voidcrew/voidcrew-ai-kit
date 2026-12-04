"""Show how full each subagent's context is.

    python tools/agent_context.py [session_id_or_transcript_dir] [--window N]

With no argument, uses the newest session under ~/.claude/projects/<this checkout>.
Context = input + cache_read + cache_creation tokens on the agent's last turn.
Window defaults to 1,000,000 for every model (Sonnet agents were seen past 500k); --window overrides.
"""
import json, sys, time
from pathlib import Path

WARN, MUST = 0.40, 0.60


def window_for(model, override):
    if override:
        return override
    return 1_000_000


def scan(path, override):
    last, model = None, None
    for line in path.open(encoding="utf8", errors="replace"):
        try:
            msg = json.loads(line).get("message") or {}
        except ValueError:
            continue
        if isinstance(msg, dict) and msg.get("usage"):
            last, model = msg["usage"], msg.get("model") or model
    if not last:
        return None
    used = last.get("input_tokens", 0) + last.get("cache_read_input_tokens", 0) + last.get("cache_creation_input_tokens", 0)
    return used, window_for(model, override)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    override = None
    if "--window" in sys.argv:
        override = int(sys.argv[sys.argv.index("--window") + 1])
        args = [a for a in args if a != str(override)]
    root = Path.home() / ".claude" / "projects"
    if args and Path(args[0]).is_dir():
        sess = Path(args[0])
    else:
        proj = root / Path.cwd().as_posix().replace(":", "-").replace("/", "-")
        sessions = [p for p in proj.iterdir() if p.is_dir() and (p / "subagents").is_dir()]
        sess = (proj / args[0]) if args else max(sessions, key=lambda p: (p / "subagents").stat().st_mtime)
    rows = []
    for t in (sess / "subagents").glob("agent-*.jsonl"):
        meta = {}
        mp = t.with_suffix(".meta.json")
        if mp.exists():
            meta = json.loads(mp.read_text(encoding="utf8"))
        r = scan(t, override)
        if r:
            rows.append((r[0] / r[1], r[0], r[1], t.stem[6:], meta.get("agentType", "?"), meta.get("description", ""), time.time() - t.stat().st_mtime))
    for frac, used, win, aid, typ, desc, age in sorted(rows, reverse=True):
        flag = "HANDOFF" if frac >= MUST else "wrap-up" if frac >= WARN else "ok"
        state = "active" if age < 120 else f"idle {int(age // 60)}m"
        print(f"{flag:8} {frac:5.0%} {used:>9,}/{win:<9,} {aid}  {typ}  {state}  {desc}")


main()
