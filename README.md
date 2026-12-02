# Tarea 3 CC3501 — ASHLIGHT - THE EIGHT NOTES (Survival Horror 2.5D)

- **Autor:** Diego Arredondo Arce
- **Curso:** CC3501 - Modelación y Computación Gráfica para Ingenier@s (Sección 01)
- **Profesores:** Nancy Hitschfeld Kahler, Valentín Muñoz Apablaza

---

## Cómo ejecutar

Desde la carpeta del proyecto (usando el entorno oficial del curso con `uv`):

```bash
uv run python t3.py
```

---

## Controles

| Tecla / Input | Acción |
| :--- | :--- |
| `W A S D` o Flechas | Mover al personaje en el plano XZ |
| `Mouse` | Apuntar la linterna en 360° |
| `F` | Prender / apagar linterna |
| `SPACE` | Saltar cinemática inicial |
| `R` | Reiniciar partida |
| `P` | Pausar / reanudar |
| `ESC` | Cerrar ventana |

---

## Componentes técnicos implementados y puntaje estimado

*(Según la tabla de puntajes de `Tarea3.pdf`: mínimo 6.0 pts + 1.0 base = 7.0, con al menos 1 Hardcore o 1 Intermedio + 1 Experto).*

| Categoría | Componente Técnico | Pts | Cómo se implementó |
| :--- | :--- | :---: | :--- |
| Principiante | Mapeo de Texturas de un Atlas | 1.0 | `get_sprite_uv()` y `crear_animacion()` en `slender.py` para recortar y animar sprite sheets (`player_sheet`, `enemy_sheet`, fogatas, árboles, ítems y tileset). |
| Intermedio | Detección y Respuesta Discreta de Colisiones | 1.5 | `CollisionManager` y `AABB` (`utils/colliders.py`) en `init_colliders()` y empuje por mínima penetración en `resolve_collisions()` para árboles y casas, más recolección de 8 notas por distancia euclidiana. |
| Intermedio | Luz Posicional con atenuación cuadrática por distancia | 1.5 | Fórmula `1 / (constant + linear*d + quadratic*d^2)` en `tarea3.frag` para las 3 fogatas, el halo cercano del jugador y la linterna. |
| Experto | Múltiples fuentes de luz de distinto tipo y en Simultáneo | 2.0 | `DirectionalLight` (noche), 4 `PointLight` (3 fogatas con parpadeo + luz cercana al jugador) y `SpotLight` (linterna 360° con toggle `F`) activas a la vez en `tarea3.frag`. |
| Hardcore | Trayectorias Curvas (Bézier / Splines) | 2.5 | `bezierCurve()` y `update_cinematic()` en `slender.py`: vuelo inicial de cámara en 3D sobre el bosque aterrizando en la posición exacta de juego. |
| Bonus | Implementar dinámica novedosa (música, efecto visual, mecánica, etc.) | 0.5 | Mecánica de supervivencia con enemigo perseguidor progresivo (Summoner), zonas seguras en fogatas con HUD 2D *(+ audio en preparación)*. |
| **Total estimado** | **Cumple Hardcore + Intermedio + Experto** | **9.0** | *(Mínimo requerido: 6.0 pts → nota máxima 7.0 con punto base).* |

---

## Estructura del proyecto

- `t3.py`: ventana principal (`Controller`), cámara 2.5D, grafo de escena (`utils.scene_graph.SceneGraph`), controles y loop principal.
- `slender.py`: primitiva `GroundedSquare`, carga de texturas, mapa procedural, colisiones, notas, enemigo, curva de Bézier, HUD y luces.
- `tarea3.vert` / `tarea3.frag`: shaders de vértices y fragmentos con múltiples luces, atenuación cuadrática y transparencia.
- `utils/`, `grafica/`, `shaders/`: módulos del equipo docente sin modificar.
- `assets/textures/`: texturas pixel art y sprite sheets.

---

## Video explicativo (Quiz 3)

- **Enlace:** *(pegar enlace de YouTube / Drive aquí antes de entregar)*

---

## Declaración de Uso de IA

Utilicé un asistente de IA como apoyo durante el desarrollo, supervisando y adaptando todo a la estructura de mi Tarea 2 y los auxiliares del curso:

- **Dudas conceptuales:** pivotes de sprites (`GroundedSquare`), iluminación bilateral en planos 2D (`abs(dot)`), `discard` con Z-buffer y apuntado de la linterna con `arctan2`.
- **Preparación de assets:** recorte y centrado de los sprite sheets del jugador y enemigo (`player_sheet.png` y `enemy_sheet.png`).
- **Apoyo en programación y depuración:** adaptación modular de la generación del mapa, colisiones AABB, lógica del enemigo, cinemática con Bézier y HUD 2D, además de revisar errores de compatibilidad y simplificar el código.
