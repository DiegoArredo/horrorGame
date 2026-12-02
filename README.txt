================================================================================
 CC3501 - Tarea 3: ASHLIGHT - THE EIGHT NOTES (Survival Horror 2.5D Pixel Art)
 Autor: Diego Arredondo Arce
 Sección 01 - Profesores: Valentín Muñoz y Nancy Hitschfeld
================================================================================

CONTROLES (en desarrollo)
-------------------------
  W A S D / Flechas : movimiento del jugador en el plano XZ
  Mouse             : apuntar linterna 360°
  F                 : prender / apagar linterna
  SPACE             : saltar cinemática inicial
  R                 : reiniciar partida (posición, notas y enemigo)
  P                 : pausar / reanudar
  ESC               : cerrar ventana

ESTRUCTURA DEL PROYECTO
-----------------------
  t3.py            : archivo principal (Controller, SceneGraph oficial, teclado
                     y loop), adaptado directamente desde mi tarea2.py.
  slender.py       : funciones auxiliares, primitiva GroundedSquare y lógica del
                     juego, adaptado desde mi invaders.py de la Tarea 2.
  tarea3.vert      : vertex shader (copia directa de tarea2.vert del curso).
  tarea3.frag      : fragment shader basado en shaders/textured_mesh_lit.frag
                     del curso + foco smoothstep y toggle de mi tarea2.frag.
  utils/           : módulos provistos por el equipo docente sin modificar
                     (scene_graph.py, shapes.py, colliders.py, camera.py, etc.).

================================================================================
 DECLARACIÓN DE USO DE IA (Política de Integración Supervisada - IS)
================================================================================
Utilicé un asistente de IA como apoyo conceptual y de programación incremental,
supervisando, entendiendo y validando cada bloque agregado.

Detalle de asistencia por componente:

1. Comprensión de mallas (`Model`), pivotes y mapeo de coordenadas UV:
   - Explicación de la diferencia entre `shapes.Square` (pivote centrado en
     [-0.5, 0.5]) y un cuadrado con pivote en el suelo (`y` en [0, 1]) para
     evitar que los sprites queden enterrados al escalar o inclinarlos hacia
     la cámara.
   - Comparación conceptual entre recortar UVs en Python por cada `Model`
     (enfoque de la Tarea 2 con `get_atlas_uv`) versus usar uniforms en el
     vertex shader, optando por mantener el enfoque de la Tarea 2 sin modificar
     el vertex shader ni `scene_graph.py`.

2. Primitivas (`utils/shapes.py` y `GroundedSquare` en `slender.py`):
   - `shapes.Square`: primitiva oficial del curso sin modificar (para el suelo).
   - `GroundedSquare`: definido en `slender.py` como copia de `shapes.Square`
     desplazado 0.5 en Y (base en `y = 0`), reutilizado por todas las entidades
     (jugador, enemigo, árboles, fogatas, casas y notas).

3. Carga de cuadros de animación y limpieza de sprite sheets (`slender.py`, `t3.py` y `assets/textures/`):
   - Preprocesamiento con Pillow de `player_sheet.png` (`288x64`, 12x2 cuadros de
     24x32: Idle y Walk de The Dark Warden) y `enemy_sheet.png` (`144x88`, 6x2
     cuadros de 24x44: Idle y Move de Summoner), eliminando los márgenes
     transparentes laterales para que giren centrados en `GroundedSquare`.
   - `get_sprite_uv(col, gl_row, cols, rows)`: versión limpia equivalente a
     `get_atlas_uv` de la Tarea 2, sin parámetros extra de recorte.
   - `crear_animacion(...)`: creación de listas de `Model` (Idle y Walk para
     jugador y enemigo) llamando a `m.init_gpu_data(pipeline)` para poder
     intercambiar `world[nodo]["mesh"]` dinámicamente en `update(dt)`, y uso
     de `cull_face=False` para permitir el espejo horizontal.

4. Piso, diccionario de texturas, movimiento WASD y cámara 2.5D (`slender.py` y `t3.py`):
   - `init_controller()`: carga de shaders y diccionario `controller.textures`
     con `GL_NEAREST` (`tileset`, `warden`, `summoner`).
   - Nodo `"ground"` en `t3.py`: `shapes.Square` oficial rotado `-90°` en X para
     acostarlo en el plano XZ usando el tile de tierra oscura `(1, 4)` de `tileset.png`.
   - `update_player()` y `update_camera()` en `slender.py`: movimiento normalizado
     en XZ con WASD + cámara `MyCam` inclinada `-50°` siguiendo al jugador con
     `resize(WIDTH, HEIGHT)` para mantener la proporción 1366x768.

5. [Etapa A] Limpieza de funciones T2 y generación procedural del mapa (`slender.py` y `t3.py`):
   - Eliminación de funciones residuales de Space Invaders en `slender.py`.
   - Carga en `controller.textures` de `tree1`, `tree2`, `campfire`, `items` y `house`.
   - `buscar_pos()` e `init_mapa()`: colocación procedural sin superposiciones de
     3 fogatas (animadas con `crear_animacion(12, 1, ...)`), 2 casas, 8 notas y
     24 árboles organizados en grupos jerárquicos del `SceneGraph` oficial
     (`campfires`, `houses`, `notes`, `trees`), ordenando las ramas de luces antes del suelo.

6. [Simplificación] Uso exclusivo de módulos oficiales del curso (`utils/`):
   - Se verificó que `utils/scene_graph.py` y `utils/shapes.py` provistos por el
     equipo docente corren de forma fluida (~35 FPS) sin necesidad de mantener
     copias modificadas en una carpeta aparte (`myUtils/` eliminada).
   - Se dejó `tarea3.vert` idéntico a `tarea2.vert` (sin uniforms sin uso) y se
     simplificó `slender.py` al estilo directo de la Tarea 2 y auxiliares
     (`np.random.uniform`, `np.sqrt`, `if/else` explícitos y `distancia_xz()`).

7. [Etapa B] Múltiples fuentes de luz simultáneas y atenuación cuadrática
   (`tarea3.frag`, `slender.py` y `t3.py`):
   - `tarea3.frag`: basado directamente en `shaders/textured_mesh_lit.frag`
     entregado por el equipo docente, integrando `u_toggleLight` y el cono
     `smoothstep` de mi `tarea2.frag`, difusa bilateral `abs(dot(...))` para
     iluminar billboards desde 360° y `discard` en `texel.a < 0.1`.
   - 3 tipos de luz simultáneos en `SceneGraph`:
     1. `DirectionalLight` nocturna azulada tenue (`night_light`, como Aux 10).
     2. `SpotLight` móvil 360° controlada con el cursor del mouse (`flashlight`,
        calculando `yaw = arctan2(dx, dz)` respecto al centro de la ventana) con
        atenuación cuadrática `1 / (kc + kl*d + kq*d^2)` y toggle con tecla `F`.
     3. 3 `PointLight` cálidas naranjas colgadas de cada fogata (como Aux 8)
        con atenuación cuadrática y parpadeo senoidal suave (`update_lights()`),
        más una `PointLight` corta (`player_light`) que sigue al jugador para
        iluminar su silueta y notas inmediatas.

8. [Etapa C] Detección y respuesta de colisiones AABB + recolección de 8 notas
   (`slender.py` y `t3.py`):
   - `init_colliders()`: registra en `utils.colliders.CollisionManager` (módulo
     docente sin modificar) cajas `AABB` para el jugador (`[-0.35, 0, -0.35]` a
     `[0.35, 1.4, 0.35]`), los 24 troncos de árboles (`±0.45`) y las 2 casas
     (`[-hx, 0, -hz]` a `[hx, 2*hy, 0.25]`, adaptado a la inclinación `-40°`).
   - `resolve_collisions()`: basado en `aux10/P5.py`, calcula `d1 = obs.min -
     player.max` y `d2 = obs.max - player.min` y empuja al jugador por el eje
     horizontal (`X` o `Z`) de menor penetración (evaluando cada eje de forma
     independiente para evitar saltos en esquinas rectangulares de las casas).
   - `update_notes()`: levitación senoidal en `Y` y detección por distancia
     euclidiana (`np.linalg.norm < 1.2`) en el plano XZ; al recoger una nota se
     oculta con `scale = [0, 0, 0]` (patrón de `invaders.py` T2), aumenta
     `controller.notes_collected` y cambia `controller.game_state` a `"VICTORIA"`
     al completar las 8 notas.

9. [Etapa D] IA del Summoner (máquina de estados), zonas seguras en fogatas y
   reinicio (`slender.py` y `t3.py`):
   - `update_enemy()`: máquina de estados finitos (`ACECHANDO`, `PERSIGUIENDO`,
     `HUYENDO`, `GAME_OVER`) basada en distancias euclidianas en XZ:
     * Revisa si el jugador está dentro del radio seguro (`<= 4.0`) de alguna
       fogata (`controller.in_safe_zone = True`) o si el enemigo se acerca
       demasiado al fuego (`< 4.5`), forzándolo a huir alejándose de la fogata.
     * En `PERSIGUIENDO`, avanza hacia el jugador volteando su sprite con
       `scale.x`, usando `enemy_walk` y escalando tanto su velocidad
       (`2.6 + 0.30 * notes_collected`) como su radio de detección
       (`14.0 + 2.5 * notes_collected`) según las notas recolectadas.
     * Si la distancia al jugador baja de `0.9` fuera de zona segura, cambia
       `controller.game_state` a `"GAME_OVER"`.
   - `reset_game()` (tecla `R`): restaura posiciones iniciales del jugador y del
     Summoner, su collider, las 8 notas (`collected = False`, escala original),
     el contador `notes_collected` y `game_state = "JUGANDO"`.

10. [Etapa E] Cinemática inicial con Curva de Bézier 3D + HUD 2D
    (`slender.py` y `t3.py`):
    - `bezierCurve(t, P0, P1, P2, P3)` (copiada de `aux11/P1.py`) y
      `update_cinematic()`: estado inicial `"CINEMATICA"` (~6 segundos, saltable
      con `SPACE`) que desplaza `top_camera.position` a lo largo de una curva de
      Bézier cúbica 3D sobre el bosque aterrizando suavemente en `[0, 4.5, 3.8]`
      (posición exacta de juego, sin saltos al pasar a `"JUGANDO"`).
    - `init_hud()` y `draw_hud()` con `pyglet.text.Label` y
      `glDisable(GL_DEPTH_TEST)` tras `world.draw()` (patrón de `aux10/P4.py`):
      muestra `"NOTAS: X / 8"`, aviso `"ZONA SEGURA"`, barra de controles,
      subtítulos de lore durante la cinemática y carteles centrales de
      `"PAUSA"`, `"VICTORIA"` y `"GAME OVER"`.
