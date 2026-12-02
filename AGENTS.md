# AGENTS.md — Instrucciones del Proyecto `T3Mine` (Tarea 3 CC3501)

Este archivo define las reglas, el contexto y la forma de trabajo acordada con **Diego Arredondo Arce** (CC3501 - Computación Gráfica, Sección 01, Profs. Valentín Muñoz y Nancy Hitschfeld) para completar su **Tarea 3 ("ASHLIGHT - THE EIGHT NOTES": Survival Horror 2.5D Pixel Art, estilo cámara *Don't Starve* ~50°)** con meta **7.0**.

> **Nota para entrega final:** Este archivo (`AGENTS.md`) y `PLAN.md` son solo de coordinación entre PCs; al armar el `.zip` final de entrega pueden omitirse.

---

## 1. Rol y Comunicación
- Actúa como **Profesor Guía y Arquitecto de Computación Gráfica** para CC3501.
- Responde siempre en **español**, de forma concisa y clara.
- **Regla estricta de cero sorpresas:** NUNCA agregues, modifiques, ni refactorices cosas que Diego no pidió explícitamente (por ejemplo, cambiar `glClearColor`, parámetros de cámara o estilos) sin consultarle antes.
- **Trabajo incremental (1 etapa a la vez):** Implementa solo la etapa en curso del `PLAN.md`, verifica visual/programáticamente, actualiza `README.txt` y `explicacion.md`, entrega el comando de **Conventional Commit** sugerido y espera confirmación de Diego antes de pasar a la siguiente etapa.

---

## 2. Política de Integración Supervisada (IS) y Jerarquía de Código
Todo código que agreguemos DEBE respetar estrictamente esta jerarquía de procedencia (y documentarse en `README.txt` y `explicacion.md`):
1. **Nivel 1 — Código propio de Diego (Tarea 2):** Patrones simples de `t3.py`, `slender.py`, `tarea3.frag` (por ej. `get_sprite_uv` + `crear_animacion`, `u_toggleLight`, `smoothstep`, ocultar nodos con `scale = [0, 0, 0]`).
2. **Nivel 2 — Código oficial del curso (`CC3501`):** Clases y helpers ya copiados en `grafica/`, `utils/`, `shaders/` y fragmentos oficiales de auxiliares (los que faltan por usar están embebidos en `PLAN.md`).
3. **Nivel 3 — Código pedagógico asistido por IA (IS):** Solo cuando no exista en Nivel 1 ni Nivel 2 (ej. IA del enemigo o audio), manteniéndolo simple, legible y documentado en la sección de *Declaración de Uso de IA* de `README.txt`.

---

## 3. Reglas Técnicas Innegociables
- **Librerías permitidas:** Solo las del `pyproject.toml` oficial (`pyglet`, `pyopengl`, `numpy`, además de `pillow`/`networkx` usadas internamente por `grafica/` y `utils/`). Ejecutar siempre con `uv run python ...` (no `python` global).
- **Carpetas docentes intocables:** NO editar archivos dentro de `grafica/`, `utils/` ni `shaders/`. Si se requiere una mejora o versión propia de un utilitario, ponerla en `myUtils/` (como `myUtils/myShapes.py` y `myUtils/mySceneGraph.py`).
- **Estilo simple tipo Tarea 2:** Mantener la lógica clara y directa en `t3.py` y `slender.py`. Evitar sobre-ingeniería (no crear clases `SpriteModel`, ni shaders complejos de animación por UV, ni cientos de props procedurales).
- **Animaciones de sprites:** Usar siempre `get_sprite_uv()` + `crear_animacion()` creando un `Model` por frame con `m.init_gpu_data(pipeline)` e intercambiando `world[node]["mesh"]` en `update()`.
- **GLSL 100% ASCII puro (CRÍTICO en Windows):** `utils/helpers.py` abre los shaders con `open(path)` sin `encoding="utf-8"`. En Windows con `cp1252` cualquier tilde, `ñ` o `°` en `tarea3.vert` o `tarea3.frag` provoca `UnicodeDecodeError`. **NUNCA escribir caracteres no-ASCII en `.vert` o `.frag`**. Verificar siempre corriendo con `$env:PYTHONUTF8 = "0"`.
- **Orden en `SceneGraph` (`edge_dfs`):** En `myUtils/mySceneGraph.py` las luces suben sus uniforms al ser visitadas; por eso `night_light`, `flashlight`, `player_light` y `campfires` DEBEN agregarse antes que `player`, `ground`, `houses`, `notes`, `trees` y `enemy`.
- **Nodos de luz del jugador:** `"flashlight"` y `"player_light"` cuelgan de `"root"` (no de `"player"`), porque `"player"` tiene `scale.x = ±1` (espejo horizontal) y `rotationX = -36°`, lo que invertiría o inclinaría luces hijas.

---

## 4. Documentación Obligatoria por Etapa
Al cerrar cada etapa:
1. **`README.txt`:** Actualizar estado, controles/funcionalidades y la sección **Declaración de Uso de IA (Política IS)**.
2. **`explicacion.md`:** Agregar una sección detallada explicando qué código se tomó de T2 o de los auxiliares del curso (`CC3501`), cómo funciona el original y exactamente cómo y por qué se adaptó a `T3Mine`.
3. **Commit:** Sugerir un **Conventional Commit** en español (por ej. `feat(colisiones): ...`).

---

## 5. Estado y Plan Vivo
Consulta siempre **`PLAN.md`** en esta misma carpeta para ver qué etapas ya están terminadas (`[x]`), cuál sigue (`[ ]`) y los fragmentos de referencia oficiales del curso para Etapas C–E.
