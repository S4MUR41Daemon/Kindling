from rich.console import Console
from rich.panel import Panel
import pyfiglet

from core import messages

console = Console()

AMBER = "color(214)"
DIM   = "color(130)"

def show_greeting(memory):
    title = pyfiglet.figlet_format("KINDLING", font="small")
    console.print(f"[{AMBER}]{title}[/]")

    last = memory.get("last_seen") if memory else None
    if last:
        body = messages.greeting_returning() + "\n" + messages.last_seen_line(last)
    elif memory:
        body = messages.greeting_returning()
    else:
        body = messages.greeting()

    console.print(Panel(f"[{AMBER}]{body}[/]", border_style=AMBER))

def print_response(text: str):
    console.print(f"[{AMBER}]{text}[/]")

def prompt() -> str:
    return console.input(f"[{DIM}]Kindling>[/] ")
