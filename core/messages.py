def greeting() -> str:
    return "Greetings, Tarnished, from beyond the fog.\nShall I turn your runes into strength?"


def greeting_returning() -> str:
    return "Welcome back, Tarnished.\nShall I turn your runes into strength?"


def farewell() -> str:
    return "Fare thee well, Tarnished."


def last_seen_line(last_seen: str) -> str:
    return f"Last seen: {last_seen}"


def confirm_delete(path: str) -> str:
    return f"Wouldst thou truly cast '{path}' into the flame? [y/N]: "


def delete_cancelled(path: str) -> str:
    return f"Stayed thy hand. '{path}' remains."


def clear_memory_confirm() -> str:
    return "All notes and history shall be lost to the fog. Proceed? [y/N]: "


def clear_memory_done() -> str:
    return "The flame is rekindled. Memory cleared."


def clear_memory_cancelled() -> str:
    return "Memory preserved. The fog stays."
