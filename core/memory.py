import os
import json

_DEFAULT = {
    "last_seen": None,
    "session_count": 0,
    "last_command": None,
    "preferences": {},
    "notes": {},
    "history": [],
}

def default_memory() -> dict:
    return {k: (v.copy() if isinstance(v, (dict, list)) else v) for k, v in _DEFAULT.items()}

def normalize_memory(memory: dict) -> dict:
    for key, val in _DEFAULT.items():
        if key not in memory:
            memory[key] = val.copy() if isinstance(val, (dict, list)) else val
    return memory

def load_memory(file_path: str) -> dict:
    if not os.path.exists(file_path):
        return default_memory()
    with open(file_path, "r") as f:
        return normalize_memory(json.load(f))

def save_memory(memory: dict, file_path: str):
    with open(file_path, "w") as f:
        json.dump(memory, f, indent=2)

def clear_memory(memory: dict) -> dict:
    session_count = memory.get("session_count", 0)
    memory.clear()
    memory.update(default_memory())
    memory["session_count"] = session_count
    return memory

def remember(memory: dict, key: str, value: str):
    memory["notes"][key] = value

def forget(memory: dict, key: str) -> bool:
    if key in memory["notes"]:
        del memory["notes"][key]
        return True
    return False

def record_command(memory: dict, command: str, limit: int = 20):
    cmd = command.strip()
    lowered = cmd.lower()
    if not cmd or lowered in ("history", "memory") or lowered.startswith("clear"):
        return
    memory["history"].append(cmd)
    if len(memory["history"]) > limit:
        memory["history"] = memory["history"][-limit:]

def format_memory(memory: dict) -> str:
    lines = [
        "Memory:",
        f"  Sessions:       {memory.get('session_count', 0)}",
        f"  Last seen:      {memory.get('last_seen') or 'never'}",
        f"  Last command:   {memory.get('last_command') or 'none'}",
        f"  Notes:          {len(memory.get('notes', {}))}",
        f"  History entries:{len(memory.get('history', []))}",
    ]
    if memory.get("notes"):
        lines.append("  Notes detail:")
        for k, v in memory["notes"].items():
            lines.append(f"    {k}: {v}")
    return "\n".join(lines)

def format_history(memory: dict) -> str:
    history = memory.get("history", [])
    if not history:
        return "No history yet."
    lines = ["History:"] + [f"  {i+1}. {cmd}" for i, cmd in enumerate(history)]
    return "\n".join(lines)
