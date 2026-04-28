import subprocess
import shutil
from .app_aliases import ALIASES


class AppNotFoundError(Exception):
    pass

class AppLaunchError(Exception):
    pass


def resolve_app(name, extra_aliases=None):
    normalized_name = name.strip().lower()
    if extra_aliases and normalized_name in extra_aliases:
        return extra_aliases[normalized_name]
    return ALIASES.get(normalized_name)

def open_app(app_name, *args, extra_aliases=None):
    resolved_app = resolve_app(app_name, extra_aliases=extra_aliases)
    if resolved_app is None:
        raise AppNotFoundError(f"No alias found for '{app_name}'")

    executable = shutil.which(resolved_app) or resolved_app
    try:
        return subprocess.Popen([executable, *args], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    except OSError as e:
        raise AppLaunchError(f"Failed to launch '{resolved_app}': {e}") from e
