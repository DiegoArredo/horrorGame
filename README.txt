================================================================================
 CC3501 - Tarea 3: Slender? (Survival Horror 2.5D Pixel Art)
 Autor: Diego Arredondo Arce
 Sección 01 - Profesores: Valentín Muñoz y Nancy Hitschfeld
================================================================================

CONTROLES (en desarrollo)
-------------------------
  W A S D / Flechas : movimiento del jugador en el plano XZ
  F                 : prender / apagar linterna
  P                 : pausar / reanudar
  ESC               : cerrar ventana

ESTRUCTURA DEL PROYECTO
-----------------------
  t3.py            : archivo principal (Controller, SceneGraph, teclado y loop),
                     adaptado directamente desde mi tarea2.py.
  slender.py       : funciones auxiliares y lógica del juego, adaptado desde
                     mi invaders.py de la Tarea 2.
  myUtils/         : versiones limpias y propias de las utilidades del proyecto
                     (partiendo por `myShapes.py`, dejando solo las primitivas
                     que se usan).
  utils/           : módulos provistos por el equipo docente sin modificar.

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

2. Primitivas limpias (`myUtils/myShapes.py`):
   - `Square`: copiado de `utils/shapes.py` (para el suelo).
   - `GroundedSquare`: único cuadrado vertical con base en `y = 0`, reutilizado
     por todas las entidades (jugador, enemigo, árboles, fogatas, casas y notas).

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
   - Nodo `"ground"` en `t3.py`: `myShapes.Square` rotado `-90°` en X para
     acostarlo en el plano XZ usando el tile de tierra oscura `(1, 4)` de `tileset.png`.
   - `update_player()` y `update_camera()` en `slender.py`: movimiento normalizado
     en XZ con WASD + cámara `MyCam` inclinada `-50°` siguiendo al jugador con
     `resize(WIDTH, HEIGHT)` para mantener la proporción 1366x768.

5. [Etapa A] Limpieza de funciones T2 y generación procedural del mapa (`slender.py` y `t3.py`):
   - Eliminación de funciones residuales de Space Invaders en `slender.py`.
   - Carga en `controller.textures` de `tree1`, `tree2`, `campfire`, `items` y `house`.
   - `buscar_pos()` e `init_mapa()`: colocación procedural sin superposiciones de
     3 fogatas (animadas con `crear_animacion(12, 1, ...)`), 2 casas, 8 notas y
     24 árboles organizados en grupos jerárquicos del `SceneGraph` (`campfires`,
     `houses`, `notes`, `trees`), ordenando las futuras ramas de luces antes del suelo.
