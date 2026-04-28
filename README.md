# Kindling

> *"Greetings, Tarnished, from beyond the fog. Shall I turn your runes into strength?"*

Asistente personal de escritorio inspirado en Melina (Elden Ring). Kindling escucha tus ordenes desde la terminal, las ejecuta sobre el sistema, recuerda contexto entre sesiones y, si le aportas muestras de voz, te responde con clonacion local mediante Coqui XTTS-v2.

No es solo un chatbot: es un companion CLI que abre apps, gestiona archivos, ejecuta macros, guarda notas y, opcionalmente, te habla con la voz que tu elijas, todo en local.

<!-- TODO: captura del greeting de Kindling con voz cargada -->
<!-- Sugerencia: docs/screenshots/greeting.png -->

---

## Estado actual

| Nivel | Nombre | Estado |
|---|---|---|
| 1 | MVP - comandos basicos | Completo |
| 2 | Automatizacion - dispatcher, archivos, apps, macros, UI | Funcional inicial |
| 3 | Memoria - contexto persistente JSON | Funcional inicial |
| 4 | Agente inteligente - planificacion semi-autonoma | Pendiente |
| 5 | Integraciones - Gmail, Calendar, Notion | Pendiente |
| 6 | Sistema avanzado - eventos y habitos | Pendiente |

Phase A de voz operativa (greeting / farewell con cache pre-renderizado). Phase B (hooks en delete/clear/macros, comando runtime `voice on/off`, regenerar cache) pendiente.

---

## Requisitos

- **Windows 10 / 11**
- **Python 3.11** (probado con 3.11.9)
- **Opcional pero recomendado**: GPU NVIDIA con >=4 GB de VRAM y driver compatible con CUDA 12.1.
- Sin GPU funciona, pero la sintesis de voz tarda varios segundos por frase.

---

## Instalacion

```powershell
git clone <tu-repo-url>
cd Kindling

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install --upgrade pip
pip install -r requirements.txt
```

Despues, instala PyTorch segun tu hardware. Esto va aparte porque las wheels CUDA viven en un indice propio:

**Con GPU NVIDIA (CUDA 12.1):**

```powershell
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**Solo CPU:**

```powershell
pip install torch torchaudio
```

Verifica que CUDA esta disponible si usaste la primera variante:

```powershell
python -c "import torch; print('CUDA:', torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU only')"
```

---

## Configuracion de voz

Kindling usa Coqui XTTS-v2 para clonar voz a partir de muestras locales que tu aportas.

1. Crea la carpeta `data/voice/melina/`.
2. Mete varios `.wav` de referencia (5-15 segundos cada uno, voz limpia, sin musica ni reverb). 10-20 muestras dan buen resultado.
3. La primera vez que arranques con voz activa, Kindling descargara el modelo XTTS-v2 (~2 GB) en `%LOCALAPPDATA%\tts\`. Es una sola vez; despues queda cacheado.
4. La aceptacion de la licencia [Coqui Public Model License](https://coqui.ai/cpml.txt) se hace automaticamente (variable de entorno `COQUI_TOS_AGREED=1` seteada por el codigo, ver `core/voice.py`).
5. Las frases estaticas (greeting, farewell) se pre-renderizan en `data/voice/cache/`. A partir del segundo arranque suenan al instante.

> **Aviso legal**: las muestras de voz NO se distribuyen con este repositorio. Cada usuario aporta las suyas y asume cualquier responsabilidad sobre el material que utilice.

<!-- TODO: captura del log mostrando "Voice: model loaded." -->

---

## Uso

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

<!-- TODO: captura del CLI con titulo KINDLING en pyfiglet + prompt -->

### Comandos disponibles

| Comando | Descripcion |
|---|---|
| `open <app> [urls/args...]` | Abre una aplicacion (acepta argumentos) |
| `list files [path]` | Lista un directorio |
| `create file <nombre> [path]` | Crea archivo vacio |
| `delete file <path>` | Elimina archivo (con confirmacion) |
| `rename file <path> <nuevo>` | Renombra archivo |
| `move file <src> <dest>` | Mueve archivo |
| `run <macro>` | Ejecuta una macro de `macros.json` |
| `macros` | Lista macros disponibles |
| `macro <name>` | Muestra una macro sin ejecutarla |
| `memory` | Resumen de memoria |
| `remember <key> <value>` | Guarda una nota |
| `forget <key>` | Elimina una nota |
| `history` | Comandos recientes |
| `clear memory` | Borra notas e historial (con confirmacion) |
| `help [comando]` | Muestra ayuda |
| `exit` / `quit` | Cierra Kindling |

---

## Configuracion local

`data/config.json` se crea al primer arranque y NO se commitea (contiene rutas locales). Ejemplo:

```json
{
  "app_aliases": {
    "vscode": "C:/Users/<tu-usuario>/AppData/Local/Programs/Microsoft VS Code/Code.exe",
    "cursor": "C:/Users/<tu-usuario>/AppData/Local/Programs/cursor/Cursor.exe"
  },
  "voice": {
    "enabled": true,
    "engine": "xtts",
    "language": "en",
    "reference_audio_dir": "data/voice/melina",
    "cache_dir": "data/voice/cache"
  }
}
```

- `app_aliases` sobrescribe los defaults portables de `tools/app_aliases.py`.
- Para desactivar la voz por completo: `voice.enabled = false`.
- El idioma actual esta fijado en ingles porque las frases tematicas son en ingles.

---

## Macros

`macros.json` define secuencias de comandos reusables. Soporta variables `{date}`, `{time}`, `{user}` y `{project}`.

```json
{
  "work": {
    "description": "Open the coding environment",
    "steps": [
      "open vscode",
      "open cursor",
      "open chrome https://www.youtube.com/ https://claude.ai"
    ]
  }
}
```

Lista las macros con `macros`, inspecciona una con `macro <name>`, ejecuta con `run <name>`.

---

## Estructura del proyecto

```text
Kindling/
+-- main.py                  - entry point, loop, logging, memoria
+-- core/
|   +-- dispatcher.py        - tabla de handlers
|   +-- config.py            - data/config.json
|   +-- macro_runner.py      - ejecuta macros.json
|   +-- memory.py            - data/memory.json
|   +-- messages.py          - frases tematicas (greeting, farewell, confirms)
|   +-- ui.py                - UI con rich + pyfiglet
|   +-- voice.py             - VoiceEngine async (XTTS-v2 voice cloning)
+-- tools/
|   +-- apps.py              - open_app, resolve_app
|   +-- files.py             - operaciones de archivos
|   +-- app_aliases.py       - aliases por defecto
+-- data/
|   +-- memory.json          - memoria persistente (no commit)
|   +-- config.json          - configuracion local (no commit)
|   +-- voice/
|       +-- melina/          - tus muestras .wav (no commit)
|       +-- cache/           - WAVs sintetizados (no commit)
+-- logs/                    - registro de comandos (no commit)
+-- macros.json              - macros del usuario
+-- requirements.txt         - dependencias
+-- README.md
+-- CLAUDE.md                - contexto y roadmap del proyecto
```

---

## Capturas

<!-- Mete aqui las capturas que quieras destacar. Sugerencia de organizacion: -->
<!--                                                                           -->
<!-- 1. docs/screenshots/greeting.png  - banner KINDLING + saludo               -->
<!-- 2. docs/screenshots/macro.png     - resultado de "run work"                -->
<!-- 3. docs/screenshots/memory.png    - resumen de memoria con notas           -->
<!-- 4. docs/screenshots/voice-log.png - log con "Voice: model loaded."         -->
<!--                                                                           -->
<!-- Sintaxis Markdown:                                                         -->
<!-- ![Greeting de Kindling](docs/screenshots/greeting.png)                     -->

*Capturas pendientes; se anadiran cuando esten preparadas.*

---

## Roadmap inmediato

- **Phase B de voz**: hooks en delete/clear/macros, comando runtime `voice on/off`, comando para regenerar cache.
- Parser de lenguaje natural separado de comandos exactos.
- Planificador semi-autonomo (Nivel 4).
- Confirmaciones ampliadas para operaciones masivas o destructivas.
- Integraciones (Gmail, Calendar, Notion) - Nivel 5.

Detalles tecnicos y de proceso en [`CLAUDE.md`](CLAUDE.md).

---

## Solucion de problemas

**El primer arranque tarda mucho y no oigo nada.**
Es normal: la primera vez se descargan ~2 GB del modelo XTTS-v2. Mira `logs/kindling.log` y espera a ver `Voice: model loaded.`. A partir de la segunda ejecucion el saludo es instantaneo (cache hit).

**`Voice: reference dir does not exist; voice disabled.`**
Falta `data/voice/melina/` o esta vacia. Anade tus `.wav` y reinicia.

**`Voice: failed to load XTTS model` con `OutOfMemoryError`.**
Tu GPU se queda sin VRAM. Cierra Chrome u otras apps que la consuman, o desactiva CUDA forzando CPU (cambio pendiente; abrir issue).

**El comando se queda colgado pidiendo `[y/n]` para la licencia CPML.**
No deberia ocurrir desde que `core/voice.py` setea `COQUI_TOS_AGREED=1`. Si te pasa con un fork antiguo, exporta antes:
```powershell
$env:COQUI_TOS_AGREED = "1"
python main.py
```

---

## Licencia

A definir por el autor. Las dependencias mantienen sus respectivas licencias (PyTorch BSD, Coqui XTTS-v2 bajo CPML, etc.).
