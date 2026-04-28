# Kindling command reference

This file documents the command surface we want Kindling to expose.

## Design goals

- Commands should be predictable.
- Exact commands should keep working even after natural language parsing exists.
- Dangerous commands should ask for confirmation.
- Output should be short, clear, and useful.
- The Elden Ring tone is welcome, but clarity wins.

## Current commands

Status: implemented unless marked as future.

### `open <app> (args...)`

Opens an application, optionally passing extra arguments.
App aliases come from portable defaults plus local overrides in `data/config.json`.

Examples:

```text
open chrome
open chrome https://claude.ai
open vscode
```

### `list files (path)`

Lists files in a directory.

Examples:

```text
list files
list files C:\Users
```

### `create file <name> (path)`

Creates an empty file.

Examples:

```text
create file notes.txt
create file notes.txt C:\Temp
```

### `delete file <path>`

Deletes a file.

Requires confirmation before deleting.

### `rename file <path> <new_name>`

Renames a file.

### `move file <src> <dest_dir>`

Moves a file into a destination directory.

### `run <macro>`

Runs a macro defined in `macros.json`.
Stops at the first clear failure.

Examples:

```text
run work
run morning
```

### `help (command)`

Shows command help.

### `exit` / `quit`

Closes Kindling.

## Memory commands

### `memory`

Shows a memory summary.

### `remember <key> <value>`

Stores a note in memory.

Example:

```text
remember default_project Kindling
```

### `forget <key>`

Removes a stored note.

### `history`

Shows recent commands.

## Macro commands

### `macros`

Lists available macros.

Expected output:

```text
Available macros:
- work: Opens coding environment
- morning: Opens morning apps
```

### `macro <name>`

Inspects one macro without running it.

Example:

```text
macro work
```

Expected output:

```text
Macro: work
Description: Opens coding environment
Steps:
1. open vscode
2. open cursor
3. open chrome https://claude.ai
```

## Natural language examples

These should eventually map to exact commands internally.

```text
abre chrome
abre chrome con claude
lista archivos de downloads
recuerda default_project como Kindling
olvida default_project
prepara mi entorno de trabajo
```

The exact commands remain the source of truth.

## Future commands to consider

### `clear memory`

Clear notes/history with confirmation. Preserves the active `session_count`.

### `explain <command>`

Explain what a command would do before running it.

### `plan <goal>`

Generate a proposed plan without executing it.
