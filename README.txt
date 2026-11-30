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
                     (`myShapes.py` con las primitivas usadas y `mySceneGraph.py`
                     con correcciones de optimización al grafo docente).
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

6. [Optimización] Diagnóstico de cuello de botella en `utils/scene_graph.py` y
   creación de `myUtils/mySceneGraph.py`:
   - Contexto: al poblar el mapa con ~48 nodos (24 árboles, 8 notas, 3 fogatas,
     2 casas, suelo, jugador y enemigo), el juego corría lento (~18.2 FPS,
     54.89 ms/frame). Le consulté a la IA cómo mejorar los FPS y me ayudó a
     perfilar el loop de render e identificar dos fallos de optimización en el
     `SceneGraph` provisto por el curso (`utils/scene_graph.py`):
     1. Reinicialización redundante en GPU en `add_node()` (línea 42):
        `mesh.init_gpu_data(pipeline)` se ejecutaba incondicionalmente en cada
        llamada a `add_node()`, recreando y sobreescribiendo el buffer en GPU
        24 veces para `tree_mesh` y 8 veces para `note_mesh` al reutilizar un
        mismo `Model`. Se corrigió en `myUtils/mySceneGraph.py` verificando
        `if mesh.gpu_data is None:` antes de inicializar.
     2. Recálculo y subida redundante de la cámara en `draw()` (líneas 180-191):
        dentro del ciclo `for src, dst in edges:` que recorre todos los nodos
        del grafo, el código original llamaba a `current_pipeline.use()`,
        `camera.get_view()` (`tr.lookAt`) y `camera.get_projection()`
        (`tr.perspective`) en cada nodo del frame, repitiendo el cálculo y la
        transferencia de matrices 4x4 a OpenGL decenas de veces por frame
        aunque la cámara solo cambia una vez por actualización y todos los
        nodos comparten el mismo `pipeline`. Se corrigió calculando `view_mat`
        y `proj_mat` una sola vez antes del ciclo y activando/subiendo el
        pipeline únicamente cuando `current_pipeline` cambia (reseteando el
        pipeline activo después de procesar nodos de luz).
   - Resultado medido en la misma escena de 48 nodos (Intel Arc Graphics):
     se pasó de 54.89 ms/frame (~18.2 FPS) a 24.42 ms/frame (~41.0 FPS), una
     mejora de 2.25x manteniendo `utils/scene_graph.py` original intacto.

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
        con atenuación cuadrática y parpadeo senoidal suave (`update_lights()`).
