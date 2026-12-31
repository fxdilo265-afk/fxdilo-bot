"""Hook-и Claude Code: ба events.jsonl менависад, ки кадом агент чӣ кор мекунад.

Танҳо номи кор навишта мешавад, на матни дархост ва на мазмуни файлҳо.
Ҳеҷ гоҳ кори Claude-ро боз намедорад: дар ҳар ҳолат бо коди 0 мебарояд.
"""
import json
import sys
import time
from pathlib import Path

LOG = Path(__file__).with_name("events.jsonl")


def label(data):
    info = data.get("tool_input") or {}
    name = str(data.get("tool_name", "")).split("__")[-1]
    path = str(info.get("file_path") or "").replace("\\", "/").rsplit("/", 1)[-1]
    text = info.get("description") or path or info.get("skill") or ""
    return f"{name}: {text}"[:140] if text else name


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    event = data.get("hook_event_name", "")
    row = {"t": time.time(), "e": event, "s": data.get("session_id", ""),
           "id": data.get("agent_id", ""), "a": data.get("agent_type") or "boss"}
    if "tool_name" in data:
        row["x"] = label(data)
    if event == "SubagentStop":
        row["x"] = " ".join(str(data.get("last_assistant_message") or "").split())[:220]
    if LOG.exists() and LOG.stat().st_size > 3_000_000:
        LOG.replace(LOG.with_name("events.old.jsonl"))
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


try:
    main()
except Exception:
    pass
