# Macro design for Kindling

This document defines the current advanced version of `macros.json`.

## Current format

Current macros are simple arrays of command strings:

```json
{
  "work": [
    "open vscode",
    "open cursor",
    "open chrome https://claude.ai"
  ]
}
```

This is simple and should keep working.

## Current target format

The next format should support metadata without breaking old macros.

```json
{
  "work": {
    "description": "Open the coding environment",
    "steps": [
      "open vscode",
      "open cursor",
      "open chrome https://claude.ai"
    ]
  },
  "morning": {
    "description": "Open morning apps",
    "steps": [
      "open chrome",
      "open calculator"
    ]
  }
}
```

## Compatibility rule

Both formats must be valid:

```json
"work": [
  "open vscode"
]
```

and:

```json
"work": {
  "description": "Open coding tools",
  "steps": [
    "open vscode"
  ]
}
```

The loader should normalize both into one internal format.

## Internal normalized format

Recommended internal shape:

```python
{
    "work": {
        "description": "Open coding tools",
        "steps": ["open vscode"]
    }
}
```

If a macro has no description, use an empty string.

## Variables

Macros should support simple variables.

Recommended variables:

- `{date}`: current date, `YYYY-MM-DD`
- `{time}`: current time, `HH:MM`
- `{user}`: Windows username
- `{project}`: default project from memory, fallback `Kindling`

Example:

```json
{
  "daily_note": {
    "description": "Create today's note",
    "steps": [
      "create file {date}.md notes"
    ]
  }
}
```

## Variable source

Variables should come from:

1. Built-in runtime values.
2. `memory["preferences"]`.
3. `memory["notes"]`.

Resolution priority:

1. Explicit built-in value wins for `{date}` and `{time}`.
2. Memory notes/preferences can provide user-defined values.
3. If a variable cannot be resolved, leave it visible and return a warning.

## Failure behavior

Current behavior executes every step and joins results.

Recommended next behavior:

- Execute steps in order.
- Stop on obvious failure.
- Return which step failed.

Example:

```text
Macro work failed at step 2:
open unknown_app

Reason:
Unknown app: 'unknown_app'. Add it to app_aliases.py.
```

## Implemented commands

### `macros`

Lists all macros.

### `macro <name>`

Shows description and steps for one macro.

### `run <macro>`

Runs the macro.

## Acceptance criteria for Sprint 2

- Old `macros.json` format still works.
- New object format works.
- `macros` lists names and descriptions.
- `macro work` shows the steps.
- Variables are substituted before execution.
- Macro errors identify the failing step.

Status: implemented.

## Next macro improvements

- Add optional `tags`.
- Add optional `risk` per macro: `low`, `medium`, `high`.
- Add optional `confirm: true` for macros that need approval.
- Add dry-run mode to show rendered steps without execution.
- Allow macro variables to be previewed before run.
