# Kindling - Contexto del proyecto

Asistente OS personal tipo Jarvis con tematica Elden Ring/Melina, construido en Python.
El objetivo es que Kindling no sea solo un chatbot: debe interpretar ordenes, actuar sobre el sistema y recordar contexto util.

## Estado actual

**Nivel 2 - Automatizacion: funcional inicial**
**Nivel 3 - Memoria: funcional inicial**

La carpeta raiz actual es `Kindling/`.

Estructura:

```text
Kindling/
+-- main.py                  <- loop de input, logging, memoria, entry point
+-- core/
|   +-- dispatcher.py        <- tabla de handlers
|   +-- config.py            <- carga/creacion de data/config.json
|   +-- macro_runner.py      <- carga macros.json
|   +-- memory.py            <- carga/guardado de data/memory.json
|   +-- messages.py          <- strings tematicos (greeting, farewell, confirms)
|   +-- ui.py                <- UI con rich + pyfiglet
|   +-- voice.py             <- VoiceEngine async (XTTS-v2 voice cloning)
+-- tools/
|   +-- __init__.py
|   +-- apps.py              <- open_app(), resolve_app()
|   +-- files.py             <- list_files(), create_file(), delete_file(), rename_file(), move_file()
|   +-- app_aliases.py       <- aliases de apps
+-- data/
|   +-- memory.json          <- memoria persistente basica
|   +-- config.json          <- configuracion local
|   +-- voice/
|       +-- melina/          <- muestras .wav de Melina (no commit)
|       +-- cache/           <- WAVs pre-renderizados (no commit)
+-- logs/
|   +-- kindling.log         <- registro de comandos y respuestas
+-- requirements.txt         <- deps (rich, pyfiglet, TTS, sounddevice, soundfile)
+-- macros.json              <- macros definidas por el usuario
```

## Comandos funcionales

- `open <app> [urls/args...]` - abre aplicacion con argumentos opcionales
- `list files [path]` - lista directorio
- `create file <nombre> [path]` - crea archivo vacio
- `delete file <path>` - elimina un archivo con confirmacion
- `rename file <path> <nuevo>` - renombra un archivo
- `move file <src> <dest>` - mueve un archivo a otro directorio
- `run <macro>` - ejecuta una secuencia definida en `macros.json`
- `macros` - lista macros disponibles con descripcion
- `macro <name>` - muestra una macro sin ejecutarla
- `memory` - muestra resumen de memoria
- `remember <key> <value>` - guarda una nota en memoria
- `forget <key>` - elimina una nota de memoria
- `history` - muestra comandos recientes
- `clear memory` - borra notas e historial con confirmacion
- `help [comando]` - muestra ayuda
- `exit` / `quit` - cierra Kindling

## UI

- `rich` + `pyfiglet` para el titulo `KINDLING`
- Color principal: `AMBER = color(214)`
- Color tenue: `DIM = color(130)`
- Prompt: `Kindling>`
- Saludo actual:

```text
Greetings, Tarnished, from beyond the fog.
Shall I turn your runes into strength?
```

Cuando existe memoria previa, muestra tambien `last_seen`.

## Memoria y logging

La memoria persistente vive en:

```text
data/memory.json
```

Comportamiento actual:

- Si `memory.json` no existe, Kindling lo crea al arrancar.
- La memoria guarda `session_count`, `last_command`, `notes` e `history`.
- Los comandos `memory`, `remember`, `forget` e `history` ya estan disponibles.
- Al cerrar, actualiza `last_seen` con la fecha actual.
- El log de actividad vive en `logs/kindling.log`.
- Actualmente se registran comandos recibidos y respuestas del dispatcher.

## Configuracion

La configuracion local vive en:

```text
data/config.json
```

Comportamiento actual:

- Si `config.json` no existe, Kindling lo crea al arrancar.
- `app_aliases` permite anadir o sobrescribir aliases de apps sin editar Python.
- Los defaults portables viven en `tools/app_aliases.py`.
- La config local gana sobre los defaults.
- `data/config.json` esta ignorado por Git porque contiene rutas locales de usuario.

Ejemplo:

```json
{
  "app_aliases": {
    "vscode": "C:/Users/CHANGE_ME/AppData/Local/Programs/Microsoft VS Code/Code.exe",
    "cursor": "C:/Users/CHANGE_ME/AppData/Local/Programs/cursor/Cursor.exe"
  }
}
```

Ejemplo actual de memoria:

```json
{
  "last_seen": "2026-04-28",
  "session_count": 3,
  "last_command": "memory",
  "preferences": {},
  "notes": {},
  "history": []
}
```

## Voz (Phase A)

Subsistema async de voz con clonacion local via Coqui XTTS-v2.

Estado actual: **funcional inicial - Phase A**.

- Habla en momentos clave: greeting al arrancar, farewell al salir.
- Las muestras de referencia viven en `data/voice/melina/*.wav` (responsabilidad del usuario, no commit).
- El cache pre-renderizado vive en `data/voice/cache/` (un .wav por `cache_key`).
- Tras el primer arranque, las frases estaticas (greeting, farewell) sonan instantaneas porque vienen de cache.
- Si no hay muestras, modelo no carga, o sounddevice falla, Kindling sigue funcionando como texto puro y loggea WARNING.
- El primer arranque descarga el modelo XTTS-v2 (~2GB).

Configuracion en `data/config.json`:

```json
{
  "voice": {
    "enabled": true,
    "engine": "xtts",
    "language": "en",
    "reference_audio_dir": "data/voice/melina",
    "cache_dir": "data/voice/cache"
  }
}
```

Pendiente (Phase B): hook en delete/clear/macros, comando runtime `voice on/off`, comando para regenerar cache.

## Roadmap

| Nivel | Nombre | Estado |
|---|---|---|
| 1 | MVP - comandos basicos | Completo |
| 2 | Automatizacion - dispatcher, archivos, apps, macros, UI | Funcional inicial |
| 3 | Memoria - contexto persistente JSON/SQLite | Funcional inicial |
| 4 | Agente inteligente - planificacion semi-autonoma | Pendiente |
| 5 | Integraciones - Gmail, Calendar, Notion | Pendiente |
| 6 | Sistema avanzado - eventos y habitos | Pendiente |

## Proximos pasos recomendados

1. Planificacion grande:
   - usar `OPUS_PLANNING_BRIEF.md` con Opus 4.7
   - decidir orden entre seguridad, parser natural, planner e integraciones

2. Mejorar UX del CLI:
   - mensajes de error mas tematicos pero claros

3. Preparar IA real:
   - separar comandos exactos de lenguaje natural
   - crear un planner simple antes de conectar un modelo
   - limitar acciones peligrosas con confirmacion

4. Mejorar seguridad:
   - ampliar confirmaciones a operaciones masivas o de sobrescritura
   - logging explicito de acciones destructivas

## Macros definidas

- `work` - abre VSCode, Cursor y Chrome con YouTube + Claude
- `morning` - abre Chrome y Calculator

Formato actual:

```json
{
  "work": {
    "description": "Open the coding environment",
    "steps": [
      "open vscode",
      "open cursor"
    ]
  }
}
```

Las macros soportan variables: `{date}`, `{time}`, `{user}` y `{project}`.
