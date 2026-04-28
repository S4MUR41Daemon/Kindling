# dispatcher.py - Cerebro de Kindling: recibe un comando en texto y lo ejecuta.
# Patron usado: tabla de handlers. Cada verbo tiene su propia funcion.

import logging

from core import messages
from core.macro_runner import (
    format_macro,
    format_macro_failure,
    format_macros,
    render_step,
    result_failed,
)
from core.memory import clear_memory, forget, format_history, format_memory, remember
from tools import (
    AppLaunchError,
    AppNotFoundError,
    create_file,
    delete_file,
    list_files,
    move_file,
    open_app,
    rename_file,
)


_macros = {}
_app_aliases = {}


def default_confirm(prompt: str) -> bool:
    return input(prompt).strip().lower() in ("y", "yes")


def set_macros(macros: dict):
    global _macros
    _macros = macros


def set_app_aliases(aliases: dict):
    global _app_aliases
    _app_aliases = aliases or {}


def handle_open(parts: list, memory=None, confirm=None) -> str:
    if len(parts) < 2:
        return "Usage: open <app> [args...]"
    app_name = parts[1]
    extra_args = parts[2:]
    try:
        open_app(app_name, *extra_args, extra_aliases=_app_aliases)
        return f"Opened {app_name}."
    except AppNotFoundError:
        logging.error(f"AppNotFoundError: unknown app '{app_name}'")
        return f"Unknown app: '{app_name}'. Add it to data/config.json."
    except AppLaunchError as e:
        logging.error(f"AppLaunchError: {e}")
        return f"Failed to launch: {e}"


def handle_list(parts: list, memory=None, confirm=None) -> str:
    if len(parts) >= 2 and parts[1].lower() == "files":
        path = parts[2] if len(parts) >= 3 else "."
    elif len(parts) >= 2:
        path = parts[1]
    else:
        path = "."

    files = list_files(path)
    if files is None:
        return f"Could not list files in '{path}'."
    if not files:
        return f"'{path}' is empty."
    return "\n".join(files)


def handle_create(parts: list, memory=None, confirm=None) -> str:
    if len(parts) < 3 or parts[1].lower() != "file":
        return "Usage: create file <name> [path]"
    filename = parts[2]
    path = parts[3] if len(parts) >= 4 else "."
    result = create_file(path, filename)
    if result is None:
        return f"Could not create '{filename}' in '{path}'."
    return f"Created {result}."


def handle_delete(parts: list, memory=None, confirm=None) -> str:
    if len(parts) < 3 or parts[1].lower() != "file":
        return "Usage: delete file <path>"
    path = parts[2]
    logging.warning(f"Destructive action requested: delete {path}")
    if not confirm(messages.confirm_delete(path)):
        logging.info("Delete cancelled by user")
        return messages.delete_cancelled(path)

    result = delete_file(path)
    if result is None:
        return f"Could not delete '{path}'."
    return f"Deleted {result}."


def handle_rename(parts: list, memory=None, confirm=None) -> str:
    if len(parts) < 4 or parts[1].lower() != "file":
        return "Usage: rename file <path> <new_name>"
    result = rename_file(parts[2], parts[3])
    if result is None:
        return f"Could not rename '{parts[2]}'."
    return f"Renamed to {result}."


def handle_move(parts: list, memory=None, confirm=None) -> str:
    if len(parts) < 4 or parts[1].lower() != "file":
        return "Usage: move file <src> <dest_dir>"
    result = move_file(parts[2], parts[3])
    if result is None:
        return f"Could not move '{parts[2]}'."
    return f"Moved to {result}."


def handle_run(parts: list, memory=None, confirm=None) -> str:
    if len(parts) < 2:
        return "Usage: run <macro_name>"
    name = parts[1].lower()
    if name not in _macros:
        return f"Unknown macro: '{name}'. Check macros.json."

    results = []
    for index, step in enumerate(_macros[name].get("steps", []), start=1):
        rendered_step, unresolved = render_step(step, memory=memory)
        if unresolved:
            reason = "Unresolved variable(s): " + ", ".join(f"{{{name}}}" for name in unresolved)
            return format_macro_failure(name, index, rendered_step, reason)

        result = dispatch(rendered_step, memory=memory, confirm=confirm)
        if result_failed(result):
            return format_macro_failure(name, index, rendered_step, result)
        results.append(result)

    if not results:
        return f"Macro {name} has no steps."
    return "\n".join(results)


def handle_macros(parts: list, memory=None, confirm=None) -> str:
    return format_macros(_macros)


def handle_macro(parts: list, memory=None, confirm=None) -> str:
    if len(parts) < 2:
        return "Usage: macro <name>"
    return format_macro(parts[1], _macros)


def handle_help(parts: list, memory=None, confirm=None) -> str:
    usage = {
        "open": "open <app> (args...)         - abre una aplicacion",
        "list": "list files (path)            - lista archivos de un directorio",
        "create": "create file <name> (path)    - crea un archivo vacio",
        "delete": "delete file <path>           - elimina un archivo",
        "clear": "clear memory                 - borra notas e historial",
        "rename": "rename file <path> <new>     - renombra un archivo",
        "move": "move file <src> <dest>       - mueve un archivo a otro directorio",
        "run": "run <macro>                  - ejecuta una macro de macros.json",
        "macros": "macros                       - lista macros disponibles",
        "macro": "macro <name>                 - muestra una macro sin ejecutarla",
        "memory": "memory                       - muestra resumen de memoria",
        "remember": "remember <key> <value>       - guarda una nota en memoria",
        "forget": "forget <key>                 - elimina una nota de memoria",
        "history": "history                      - muestra comandos recientes",
        "help": "help (comando)               - muestra esta ayuda",
        "exit": "exit / quit                  - cierra Kindling",
    }
    if len(parts) >= 2 and parts[1] in usage:
        return usage[parts[1]]
    return "Comandos disponibles:\n" + "\n".join(f"  {v}" for v in usage.values())


def handle_memory(parts: list, memory=None, confirm=None) -> str:
    if memory is None:
        return "Memory not available."
    return format_memory(memory)


def handle_remember(parts: list, memory=None, confirm=None) -> str:
    if memory is None:
        return "Memory not available."
    if len(parts) < 3:
        return "Usage: remember <key> <value>"
    key = parts[1]
    value = " ".join(parts[2:])
    remember(memory, key, value)
    return f"Remembered {key}."


def handle_forget(parts: list, memory=None, confirm=None) -> str:
    if memory is None:
        return "Memory not available."
    if len(parts) < 2:
        return "Usage: forget <key>"
    key = parts[1]
    if forget(memory, key):
        return f"Forgot {key}."
    return f"I do not remember {key}."


def handle_history(parts: list, memory=None, confirm=None) -> str:
    if memory is None:
        return "Memory not available."
    return format_history(memory)


def handle_clear(parts: list, memory=None, confirm=None) -> str:
    if len(parts) != 2 or parts[1].lower() != "memory":
        return "Usage: clear memory"
    if memory is None:
        return "Memory not available."
    if not confirm(messages.clear_memory_confirm()):
        return messages.clear_memory_cancelled()

    clear_memory(memory)
    return messages.clear_memory_done()


HANDLERS = {
    "open": handle_open,
    "list": handle_list,
    "create": handle_create,
    "delete": handle_delete,
    "clear": handle_clear,
    "rename": handle_rename,
    "move": handle_move,
    "run": handle_run,
    "macros": handle_macros,
    "macro": handle_macro,
    "help": handle_help,
    "memory": handle_memory,
    "remember": handle_remember,
    "forget": handle_forget,
    "history": handle_history,
}


def dispatch(command: str, memory=None, confirm=None) -> str:
    parts = command.strip().split()
    if not parts:
        return "No command entered."

    verb = parts[0].lower()
    handler = HANDLERS.get(verb)
    if handler is None:
        return f"Unknown command: '{verb}'. Type 'help' to see available commands."

    if confirm is None:
        confirm = default_confirm

    return handler(parts, memory=memory, confirm=confirm)
