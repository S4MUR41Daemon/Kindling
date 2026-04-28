import json
import os
from datetime import date, datetime


FAILURE_PREFIXES = (
    "Unknown command:",
    "Unknown app:",
    "Failed to launch:",
    "Could not ",
    "Usage:",
    "Memory not available.",
)


def _macro_path(path: str) -> str:
    return os.path.join(os.path.dirname(os.path.dirname(__file__)), path)


def normalize_macros(raw_macros: dict) -> dict:
    normalized = {}
    for name, definition in raw_macros.items():
        macro_name = str(name).lower()
        if isinstance(definition, list):
            normalized[macro_name] = {
                "description": "",
                "steps": [str(step) for step in definition],
            }
        elif isinstance(definition, dict):
            steps = definition.get("steps", [])
            if not isinstance(steps, list):
                steps = []
            normalized[macro_name] = {
                "description": str(definition.get("description", "")),
                "steps": [str(step) for step in steps],
            }
    return normalized


def load_macros(path="macros.json") -> dict:
    full_path = _macro_path(path)
    if not os.path.exists(full_path):
        return {}
    with open(full_path, "r", encoding="utf-8") as f:
        return normalize_macros(json.load(f))


def format_macros(macros: dict) -> str:
    if not macros:
        return "No macros defined."
    lines = ["Available macros:"]
    for name in sorted(macros):
        description = macros[name].get("description") or "No description"
        lines.append(f"- {name}: {description}")
    return "\n".join(lines)


def format_macro(name: str, macros: dict) -> str:
    macro = macros.get(name.lower())
    if macro is None:
        return f"Unknown macro: '{name}'. Check macros.json."

    lines = [f"Macro: {name.lower()}"]
    description = macro.get("description")
    if description:
        lines.append(f"Description: {description}")

    steps = macro.get("steps", [])
    if not steps:
        lines.append("Steps: none")
        return "\n".join(lines)

    lines.append("Steps:")
    for index, step in enumerate(steps, start=1):
        lines.append(f"{index}. {step}")
    return "\n".join(lines)


def build_macro_variables(memory=None) -> dict:
    variables = {
        "date": date.today().isoformat(),
        "time": datetime.now().strftime("%H:%M"),
        "user": os.environ.get("USERNAME") or os.environ.get("USER") or "user",
        "project": "Kindling",
    }

    if memory:
        preferences = memory.get("preferences", {})
        notes = memory.get("notes", {})
        variables.update({str(k): str(v) for k, v in preferences.items()})
        variables.update({str(k): str(v) for k, v in notes.items()})
        variables["date"] = date.today().isoformat()
        variables["time"] = datetime.now().strftime("%H:%M")
        variables["project"] = (
            notes.get("default_project")
            or preferences.get("default_project")
            or variables.get("project")
            or "Kindling"
        )

    return {key: str(value) for key, value in variables.items()}


def render_step(step: str, memory=None) -> tuple[str, list[str]]:
    variables = build_macro_variables(memory)
    rendered = step
    unresolved = []

    for key, value in variables.items():
        rendered = rendered.replace("{" + key + "}", value)

    cursor = 0
    while True:
        start = rendered.find("{", cursor)
        if start == -1:
            break
        end = rendered.find("}", start + 1)
        if end == -1:
            break
        unresolved.append(rendered[start + 1:end])
        cursor = end + 1

    return rendered, unresolved


def result_failed(result: str) -> bool:
    return result.startswith(FAILURE_PREFIXES)


def format_macro_failure(name: str, step_index: int, step: str, reason: str) -> str:
    return (
        f"Macro {name} failed at step {step_index}:\n"
        f"{step}\n\n"
        f"Reason:\n"
        f"{reason}"
    )
