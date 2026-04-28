import sys
import os
import logging
sys.path.insert(0, os.path.dirname(__file__))
from core.config import load_config
from core.memory import save_memory, load_memory, record_command
from datetime import date
from core.dispatcher import dispatch, set_app_aliases, set_macros
from core.macro_runner import load_macros
from core.ui import show_greeting, print_response, prompt
from core import messages
from core.voice import VoiceEngine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

os.makedirs(os.path.join(BASE_DIR, "logs"), exist_ok=True)
logging.basicConfig(
    filename=os.path.join(BASE_DIR, "logs", "kindling.log"),
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
MEMORY_PATH = os.path.join(BASE_DIR, "data", "memory.json")
CONFIG_PATH = os.path.join(BASE_DIR, "data", "config.json")


def _resolve_voice_paths(voice_config: dict) -> dict:
    """Make relative voice paths absolute against BASE_DIR."""
    resolved = dict(voice_config)
    for key in ("reference_audio_dir", "cache_dir"):
        path = resolved.get(key)
        if path and not os.path.isabs(path):
            resolved[key] = os.path.join(BASE_DIR, path)
    return resolved


def main():
    config = load_config(CONFIG_PATH)
    set_app_aliases(config.get("app_aliases", {}))
    set_macros(load_macros())

    voice = VoiceEngine(_resolve_voice_paths(config.get("voice", {})))

    memory = load_memory(MEMORY_PATH)
    memory["session_count"] += 1
    save_memory(memory, MEMORY_PATH)

    show_greeting(memory)
    if memory.get("last_seen"):
        voice.speak(messages.greeting_returning(), cache_key="greeting_returning")
    else:
        voice.speak(messages.greeting(), cache_key="greeting")

    try:
        while True:
            try:
                command = prompt().strip()
            except (EOFError, KeyboardInterrupt):
                print_response("\n" + messages.farewell())
                break

            if command.lower() in ("exit", "quit"):
                print_response(messages.farewell())
                break

            if not command:
                continue

            logging.info(f"Command received: {command}")
            record_command(memory, command)
            memory["last_command"] = command
            result = dispatch(command, memory=memory)
            save_memory(memory, MEMORY_PATH)
            logging.info(f"Response: {result}")
            print_response(result)
    finally:
        memory["last_seen"] = str(date.today())
        save_memory(memory, MEMORY_PATH)
        voice.speak_blocking(messages.farewell(), cache_key="farewell")
        voice.shutdown()


if __name__ == "__main__":
    main()
