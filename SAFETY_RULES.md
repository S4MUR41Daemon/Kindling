# Safety rules for Kindling

Kindling acts on the operating system, so safety must be designed into commands.

## Principle

Exact, reversible, low-risk actions can run immediately.

Destructive, broad, or ambiguous actions require confirmation.

Current status:

- Safety rules are documented.
- Confirmation for `delete file` is implemented.
- `clear memory` also asks for confirmation.
- Future safety work should focus on bulk actions, overwrites, folder operations, and natural language plans.

## Risk levels

## Low risk

Can run without confirmation.

Examples:

- `open chrome`
- `list files`
- `memory`
- `history`
- `macros`

## Medium risk

Usually safe, but should produce clear output.

Examples:

- `create file notes.txt`
- `rename file old.txt new.txt`
- `move file note.txt C:\Temp`
- `remember key value`
- `forget key`

Future rule:

- These can run without confirmation if they target one explicit item.
- If a command targets many items, ask first.

## High risk

Must ask for confirmation.

Examples:

- `delete file <path>`
- deleting folders
- moving many files
- overwriting existing files
- running shell commands
- applying natural language actions to broad folders

## Confirmation design

Confirmation should show:

- action
- target
- consequence

Example:

```text
Delete file?
Target: C:\Temp\notes.txt
This cannot be undone by Kindling.
Type yes to continue:
```

Only `yes` confirms.

Anything else cancels.

## Logging rules

Always log:

- commands received
- responses
- failed actions
- confirmed destructive actions
- canceled destructive actions

Do not log secrets if future integrations use tokens or credentials.

## Natural language safety

Natural language commands must be more conservative than exact commands.

Example:

```text
organiza descargas
```

Kindling should not move files immediately.

Expected flow:

1. Analyze.
2. Propose plan.
3. Ask confirmation.
4. Execute.
5. Summarize.

## Future blocked commands

These should not exist until there is a strong safety model:

- arbitrary shell execution
- recursive delete
- system cleanup
- registry edits
- credential management
- email sending without preview

## Acceptance criteria for Sprint 4

- `delete file` asks for confirmation.
- Canceling leaves the file untouched.
- Confirming logs the action.
- The UI makes the target path clear.

Status: implemented for single-file deletion.

## Recommended next implementation

Extend the existing dispatcher-level `confirm` callable to new high-risk actions.

Later targets:

- folder deletion
- bulk moves
- overwrite operations
- natural language actions affecting many files
