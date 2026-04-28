# Roadmap colaborativo de Kindling

Este roadmap esta pensado para trabajar en paralelo sin pisarnos archivos.

## Principio de trabajo

Kindling debe avanzar por capas:

1. Primero comandos exactos y seguros.
2. Luego memoria util.
3. Luego automatizacion mejorada.
4. Luego lenguaje natural.
5. Luego voz e integraciones.

La IA no debe sustituir tools claras. Primero se construyen acciones explicitas; despues se anade interpretacion inteligente encima.

## Sprint 1 - Memoria util

Estado: implementado.

Objetivo:

Convertir `data/memory.json` en una memoria minimamente util para sesiones reales.

Features:

- Crear estructura por defecto de memoria.
- Guardar `session_count`.
- Guardar `last_command`.
- Guardar historial corto de comandos.
- Anadir comando `memory`.
- Anadir comando `remember <key> <value>`.
- Anadir comando `forget <key>`.
- Anadir comando `history`.

Archivos candidatos:

- `core/memory.py`
- `core/dispatcher.py`
- `main.py`

Criterios de aceptacion:

- Si `data/memory.json` no existe, se crea con estructura completa.
- `memory` muestra un resumen legible.
- `remember player_name Dani` guarda `notes.player_name = "Dani"`.
- `forget player_name` elimina esa nota.
- `history` muestra los ultimos comandos.
- El historial no crece sin limite.

## Sprint 2 - Macros avanzadas

Estado: implementado.

Objetivo:

Hacer que las macros sean mas utiles y explicables.

Features:

- Comando `macros` para listar macros disponibles.
- Soportar descripcion por macro.
- Soportar variables simples:
  - `{date}`
  - `{time}`
  - `{user}`
  - `{project}`
- Mejorar errores cuando falla un paso.

Archivos candidatos:

- `core/macro_runner.py`
- `core/dispatcher.py`
- `macros.json`
- `core/memory.py` si se usan preferencias

Criterios de aceptacion:

- `macros` lista nombres y descripcion.
- `run work` sigue funcionando.
- Una macro puede usar variables.
- Si una macro falla, Kindling dice que paso fallo.

## Sprint 3 - Parser natural ligero

Objetivo:

Aceptar frases simples sin depender todavia de un modelo externo.

Ejemplos:

- `abre chrome`
- `abre chrome con youtube`
- `lista archivos de downloads`
- `recuerda mi proyecto como Kindling`

Archivos candidatos:

- `core/parser.py`
- `core/dispatcher.py`

Criterios de aceptacion:

- Los comandos exactos existentes siguen funcionando.
- El parser natural traduce frases simples a comandos internos.
- Si no entiende algo, pide una orden mas concreta.

## Sprint 4 - Seguridad y confirmaciones

Estado: iniciado.

Objetivo:

Evitar acciones peligrosas sin confirmacion.

Features:

- Confirmar antes de `delete file`. Implementado.
- Confirmar antes de `clear memory`. Implementado.
- Confirmar antes de mover muchos archivos.
- Registrar acciones destructivas en log.
- Crear helper comun de confirmacion. Implementado como callable `confirm`.

Archivos candidatos:

- `core/ui.py`
- `core/dispatcher.py`
- `tools/files.py`

Criterios de aceptacion:

- No se elimina un archivo sin `yes`.
- Se puede cancelar con `no`.
- El mensaje es claro y no ambiguo.
 
Pendiente:

- extender confirmaciones a sobrescrituras, carpetas y acciones masivas

## Sprint 5 - Voz

Objetivo:

Anadir entrada/salida por voz sin romper la CLI.

Features:

- TTS local inicial.
- Comando opcional para hablar respuestas.
- Entrada por voz como modo separado.

Criterios de aceptacion:

- La CLI sigue funcionando sin dependencias de voz.
- Si faltan dependencias, Kindling da un mensaje claro.

## Division recomendada del trabajo

Claude Code:

- Ideal para implementar una feature cerrada con tests o verificacion manual.
- Debe tocar un conjunto pequeno de archivos.
- Debe dejar resumen de cambios y comandos probados.

Nosotros:

- Definir comportamiento.
- Revisar trade-offs.
- Crear/actualizar docs.
- Integrar cambios si hay conflictos.
- Disenar la siguiente capa.

## Estado sugerido ahora

Empezar por Sprint 3 o Sprint 4.

Sprint 1 ya implemento:

- `memory`
- `remember <key> <value>`
- `forget <key>`
- `history`
- estructura completa de `data/memory.json`

Sprint 2 ya implemento:

- `macros`
- `macro <name>`
- descripciones de macros
- variables `{date}`, `{time}`, `{user}`, `{project}`
- mejores errores en `run <macro>`

Paso 2 focal ya implemento:

- `data/config.json` para aliases locales de apps
- `core/config.py`
- defaults portables en `tools/app_aliases.py`
- config local con prioridad sobre defaults
- `.gitignore` para config, memoria y logs locales

Las siguientes features candidatas son:

- Sprint 3: parser natural ligero
- Sprint 4: confirmaciones de seguridad

## Planificacion grande con Opus

Antes de implementar Sprint 3 o Sprint 4, se recomienda pedir a Opus 4.7 una planificacion amplia usando `OPUS_PLANNING_BRIEF.md`.

Preguntas clave:

- confirmar si seguridad debe ir antes que parser natural
- definir la arquitectura de planner
- decidir cuando pasar de JSON a SQLite
- priorizar voz e integraciones
- separar tareas para Claude Code, Codex y trabajo humano
