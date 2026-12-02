# Guía Técnica y de Estudio — `ASHLIGHT - THE EIGHT NOTES` (Tarea 3 CC3501)

Este documento resume **qué hace cada parte de tu código**, **de qué archivo de tu Tarea 2 o auxiliares del curso viene**, y **qué decisiones diferentes tomaste y por qué**, para que puedas explicarlo con seguridad en el video del Quiz 3 (máx. 3 minutos).

> **Recuerda lo que dice `Tarea3.pdf` sobre el video:** *"No debe explicar línea por línea su código, sino la lógica general de su proyecto y las principales funciones"* y mostrar en ejecución dónde se ven las componentes técnicas.

---

## 1. Arquitectura General (`t3.py` y `slender.py`)

El proyecto usa exactamente la misma separación de tu Tarea 2 ([tarea2.py](file:///home/arre/Documents/GraficaT3/SpaceInvaders/tarea2.py) + [invaders.py](file:///home/arre/Documents/GraficaT3/SpaceInvaders/invaders.py)) y los módulos oficiales del curso en `utils/` sin modificarlos (`SceneGraph`, `shapes`, `colliders`, `FreeCamera`, `Model`, `Texture`, `Material`, luces):

- **[t3.py](file:///home/arre/Documents/GraficaT3/horrorGame/t3.py):** ventana `Controller(Window)` (1366×768), creación de la cámara `top_camera`, las animaciones, el grafo `world = SceneGraph(top_camera)`, eventos de teclado/mouse (`on_key_press`, `on_key_release`, `on_mouse_motion`), `update(dt)` a 60 FPS y `on_draw()`.
- **[slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py):** todas las funciones de inicialización y actualización (`init_controller`, `init_mapa`, `init_colliders`, `init_hud`, `update_player`, `resolve_collisions`, `update_notes`, `update_enemy`, `reset_game`, `update_camera`, `bezierCurve`, `update_cinematic`, `draw_hud`, `update_lights`, `get_sprite_uv`, `crear_animacion` y `MyCam`).
- **[tarea3.vert](file:///home/arre/Documents/GraficaT3/horrorGame/tarea3.vert):** idéntico a [tarea2.vert](file:///home/arre/Documents/GraficaT3/SpaceInvaders/tarea2.vert).
- **[tarea3.frag](file:///home/arre/Documents/GraficaT3/horrorGame/tarea3.frag):** basado en [textured_mesh_lit.frag](file:///home/arre/Documents/GraficaT3/horrorGame/shaders/textured_mesh_lit.frag) del curso (`aux10`) + tu foco `smoothstep` y `u_toggleLight` de [tarea2.frag](file:///home/arre/Documents/GraficaT3/SpaceInvaders/tarea2.frag).

### Diferencias principales respecto a tu Tarea 2
1. **Movimiento en 2D (plano XZ):** además de `left`/`right`, agregamos `up`/`down` para caminar en todo el bosque.
2. **Diccionario de texturas (`controller.textures`):** en T2 había un solo `atlas.png`; aquí cargamos varias hojas pixel art (`tileset`, `warden`, `summoner`, `tree1`, `tree2`, `campfire`, `items`, `house`) con `GL_NEAREST` para que los píxeles no se vean borrosos.
3. **Cursor libre (sin `set_exclusive_mouse(True)`):** dejamos el cursor visible/libre para apuntar la linterna en 360° con la posición `(x, y)` del mouse.
4. **Cámara 2.5D inclinada `-50°`:** `top_camera` es `MyCam` (igual que T2) posicionada `[0.0, 4.5, 3.8]` detrás del jugador y mirando `-50°` hacia abajo, llamando a `top_camera.resize(WIDTH, HEIGHT)` para que use la proporción `1366/768` y no estire los sprites.

---

## 2. Primitivas, Texturas de Atlas y Animaciones (`1.0 pts` — Principiante)

*Componente oficial de `Tarea3.pdf`: **Mapeo de Texturas de un Atlas**.*

### De dónde viene
- `shapes.Square` de [utils/shapes.py](file:///home/arre/Documents/GraficaT3/horrorGame/utils/shapes.py#L51-L73) (usado en [aux8/p2.py](file:///home/arre/Documents/GraficaT3/CC3501/auxiliares2026-1/aux8/p2.py#L111-L118)).
- `get_atlas_uv()` de tu [invaders.py](file:///home/arre/Documents/GraficaT3/SpaceInvaders/invaders.py#L269-L290) y [aux6/P2-AB.py](file:///home/arre/Documents/GraficaT3/CC3501/auxiliares2026-1/aux6/P2-AB.py#L45-L55).
- `Model.init_gpu_data(pipeline)` visto en [aux9_Spotlights.py](file:///home/arre/Documents/GraficaT3/CC3501/auxiliares2024-1/aux9_Spotlights.py#L68).

### Decisiones importantes y por qué
1. **`shapes.Square` para el suelo vs `GroundedSquare` para sprites ([slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L15-L29)):**
   - El suelo usa `shapes.Square` oficial (centrado en `[-0.5, 0.5]`), rotado `-90°` en X para acostarlo horizontal en `y = 0` y escalado `[60, 60, 1]`.
   - Para los personajes, árboles, casas, fogatas y notas definimos `GroundedSquare`: es el mismo cuadrado, pero con `y` en `[0.0, 1.0]` en vez de `[-0.5, 0.5]`. Así el pivote `(0, 0, 0)` queda justo en los **pies/base** del sprite; al escalarlos o inclinarlos `-36°` hacia la cámara, quedan apoyados exactamente en el suelo y nada queda enterrado.
2. **`get_sprite_uv(col, gl_row, cols, rows)` ([slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L725-L734)):**
   - Es la misma fórmula que `get_atlas_uv` de T2, pero usando cantidad de columnas y filas (`1 / cols` y `1 / rows`) para que funcione con cualquier sprite sheet (jugador `12×2`, enemigo `6×2`, fogatas `12×1`, tileset `11×7`, árboles `16×4`, ítems `14×25`).
   - Como `Texture` del curso voltea verticalmente las imágenes (`FLIP_TOP_BOTTOM`), en OpenGL la fila `gl_row = 0` es la fila **inferior** de la imagen.
3. **Sprite sheets recortados (`player_sheet.png` y `enemy_sheet.png`):**
   - Los PNG originales traían mucho espacio transparente lateral para otras animaciones, haciendo que el personaje saltara hacia un costado al voltearse. Se recortaron centrados en 2 filas limpias: Idle arriba (`gl_row=1`) y Walk/Move abajo (`gl_row=0`).
4. **`crear_animacion()` + `cull_face=False` ([slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L737-L749)):**
   - Crea una lista de `Model` (uno por cuadro) y llama `m.init_gpu_data(pipeline)` en cada uno. Luego en `update()` simplemente cambiamos `world["player"]["mesh"] = frames[frame_actual]` según `controller.time`.
   - Usamos `cull_face=False` porque al girar un personaje hacia la izquierda ponemos `scale.x` negativo; eso invierte el orden de los triángulos y con culling activado OpenGL lo volvería invisible.

---

## 3. Grafo de Escena Jerárquico y Mapa Procedural (`t3.py` e `init_mapa`)

### Estructura del Scene Graph (`utils.scene_graph.SceneGraph` oficial)
```text
root
├── night_light          (DirectionalLight nocturna tenue)
├── flashlight           (SpotLight blanca 360° controlada con el mouse, toggle F)
├── player_light         (PointLight halo corto siguiendo al jugador)
├── campfires
│   ├── campfire_0
│   │   ├── campfire_light_0   (PointLight naranja cálida con parpadeo)
│   │   └── campfire_sprite_0  (GroundedSquare animado 12x1)
│   ├── campfire_1  (luz + sprite)
│   └── campfire_2  (luz + sprite)
├── player               (GroundedSquare animado Idle/Walk, rotX -36°, scale.x ±1)
├── ground               (shapes.Square 60x60 rotado -90° en X)
├── houses               (house_0 .. house_1, rotX -40°)
├── notes                (note_0 .. note_7, levitan en Y)
├── trees                (tree_0 .. tree_23, 2 tipos de Blood Tree)
└── enemy                (GroundedSquare Summoner Idle/Walk, rotX -36°)
```

### Dos decisiones clave del grafo
1. **Por qué las luces van primero en el grafo:** `SceneGraph.draw()` recorre los nodos en profundidad (`edge_dfs`) en el orden en que se agregaron. Al agregar `night_light`, `flashlight`, `player_light` y `campfires` antes que el piso, jugador, casas, notas, árboles y enemigo, nos aseguramos de que todas las luces ya hayan subido sus uniforms al shader antes de dibujar cualquier malla.
2. **Por qué `flashlight` y `player_light` cuelgan de `"root"` y no de `"player"`:** el nodo `"player"` tiene `scale.x = ±1` (al mirar izquierda/derecha) y `rotation.x = -36°` (inclinación del billboard). Si la linterna fuera hija de `"player"`, al voltear el sprite el haz de luz se invertiría. Colgándola de `"root"` y copiando la posición del jugador en `update_lights()` evitamos ese problema.
3. **Generación del mapa (`buscar_pos` e `init_mapa`, [slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L90-L276)):** coloca aleatoriamente 3 fogatas, 2 casas, 8 notas y 24 árboles guardando una lista `ocupados` con radios mínimos (dejando libre el origen `(0, 0)` del jugador y `(8, -8)` del enemigo) para que nada se superponga. Además cada fogata es un nodo padre (`campfire_i`) del que cuelgan su luz y su sprite, usando herencia de transformaciones del grafo.

---

## 4. Iluminación Múltiple Simultánea (`2.0 pts` — Experto) y Atenuación Cuadrática (`1.5 pts` — Intermedio)

*Componentes oficiales de `Tarea3.pdf`:*
- ***Múltiples fuentes de luz de distinto tipo y en Simultáneo*** *(Experto, 2.0 pts)*
- ***Luz Posicional con atenuación cuadrática por distancia*** *(Intermedio, 1.5 pts)*

### Las 3 clases de luz activas al mismo tiempo
1. **`DirectionalLight` (`night_light`):** luz ambiental nocturna muy oscura (`ambient=[0.015, 0.015, 0.02]`), para que el bosque sea tenebroso y no veas al enemigo sin alumbrarlo.
2. **`PointLight` (4 en total):**
   - 3 fogatas cálidas naranjas (`campfire_light_0..2`) con parpadeo suave usando `sin()` en `update_lights()`.
   - 1 luz corta pegada al jugador (`player_light`) para distinguir tu propio personaje y las notas justo a tus pies (ya que la linterna apunta hacia adelante).
3. **`SpotLight` (`flashlight`):** linterna blanca de largo alcance que gira 360° siguiendo el cursor del mouse y se prende/apaga con la tecla `F`.

### Atenuación cuadrática física en [tarea3.frag](file:///home/arre/Documents/GraficaT3/horrorGame/tarea3.frag#L84-L130)
Tanto `computePointLight` como `computeSpotLight` calculan la distancia $d = \|\text{light.position} - \text{fragPos}\|$ por fragmento y atenúan la luz con:

$$\text{attenuation} = \frac{1}{k_c + k_l \cdot d + k_q \cdot d^2}$$

- En las **fogatas** y `player_light` usamos coeficientes mayores (`linear=0.55, quadratic=0.65`) para crear un círculo cálido acotado alrededor del fuego.
- En la **linterna** usamos coeficientes pequeños (`linear=0.03, quadratic=0.006`) para que el haz llegue lejos entre los árboles.

### Los 4 cambios exactos en [tarea3.frag](file:///home/arre/Documents/GraficaT3/horrorGame/tarea3.frag) respecto a `shaders/textured_mesh_lit.frag`
1. **`uniform bool u_toggleLight`:** igual que en tu [tarea2.frag](file:///home/arre/Documents/GraficaT3/SpaceInvaders/tarea2.frag), permite prender y apagar la `SpotLight` con la tecla `F`.
2. **Cono `smoothstep` en `computeSpotLight`:** tomado directamente de tu [tarea2.frag](file:///home/arre/Documents/GraficaT3/SpaceInvaders/tarea2.frag#L31-L37) (`normalize(fragPos - light.position)` y `smoothstep(outerCutOff, cutOff, angle)`) para tener un borde suave del foco.
3. **`abs(dot(normal, lightDir))` en vez de `max(..., 0.0)`:** como los sprites 2.5D son planos 2D con normal hacia `+Z`, con `max` cualquier luz detrás de un árbol daba `0` y el sprite quedaba completamente negro. Con `abs` los sprites reciben luz desde los 360°.
4. **`if (texel.a < 0.1) discard;`:** descarta los píxeles transparentes del sprite antes de escribir en el Z-buffer; sin `discard`, los bordes transparentes de un árbol taparían al jugador o al enemigo que pasen por detrás.

### Cómo apunta la linterna en 360° (`update_lights`, [slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L705-L721))
Como la cámara sigue al jugador con offset fijo, el jugador siempre queda en el **centro de la ventana `(width/2, height/2)`**. Calculamos el vector desde el centro al cursor `(dx, dz)` (invirtiendo `y` porque arriba en pantalla es `-Z` en el mundo) y sacamos el ángulo con `yaw = np.arctan2(dx, dz)`. Luego aplicamos `rotation = [0.18, yaw, 0.0]` (los `0.18 rad` inclinan un poco el haz hacia el suelo).

---

## 5. Colisiones AABB y Recolección de Notas (`1.5 pts` — Intermedio)

*Componente oficial de `Tarea3.pdf`: **Detección y Respuesta Discreta de Colisiones**.*

### De dónde viene
- `CollisionManager` y `AABB` de [utils/colliders.py](file:///home/arre/Documents/GraficaT3/horrorGame/utils/colliders.py) sin modificar.
- Empuje de resolución basado en `resolve_collision` de [aux10/P5.py](file:///home/arre/Documents/GraficaT3/CC3501/auxiliares2026-1/aux10/P5.py#L96-L119).
- Ocultado con `scale = [0, 0, 0]` igual que en tu [invaders.py](file:///home/arre/Documents/GraficaT3/SpaceInvaders/invaders.py#L195).

### Cómo funciona y qué adaptamos
1. **`init_colliders()` ([slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L280-L304)):**
   - Crea una caja `AABB` para el jugador (`±0.35`), una para cada tronco de los 24 árboles (`±0.45`, más angosta que la copa para poder caminar bajo las hojas) y una para cada casa.
   - **Decisión en casas (`z_max = 0.25`):** como las casas están inclinadas `-40°` hacia `-Z`, su fachada apoya en `z = 0`. Dejar el frente de la caja en `+0.25` evita chocar con un muro invisible frente a la puerta.
2. **`resolve_collisions()` ([slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L340-L385)):**
   - Se ejecuta justo después de `update_player()` y antes de `update_camera()` para que la cámara no vibre al chocar.
   - Calcula `d1 = obs.min - player_col.max` y `d2 = obs.max - player_col.min` igual que en `aux10/P5.py`.
   - **Mejora respecto a `aux10/P5.py`:** en vez de comparar `norm(d1)` vs `norm(d2)` (que falla en esquinas de cajas rectangulares anchas como las casas), elegimos el empuje más corto en `X` (`pen_x`) y en `Z` (`pen_z`) por separado, y empujamos al jugador solo en el eje de menor penetración. Así se desliza suave por paredes y esquinas sin saltos.
3. **`update_notes()` ([slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L389-L412)):**
   - Hace flotar las 8 notas con `sin()` en `Y`.
   - Chequea la distancia euclidiana en XZ con `distancia_xz(player_pos, note["position"]) < 1.2`.
   - Al recogerla, oculta la nota con `scale = [0, 0, 0]` y suma `notes_collected`. Al llegar a `8/8` cambia `game_state = "VICTORIA"`.

---

## 6. IA del Enemigo (`Summoner`), Zonas Seguras y Reinicio

### Cómo funciona `update_enemy()` ([slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L416-L511))
Máquina de estados simple basada en distancias euclidianas (`distancia_xz`) en el plano XZ:
1. **Zonas seguras en fogatas (`safe_radius = 4.0`):** si el jugador está dentro de `4.0` unidades de una fogata (`in_safe_zone = True`) o el enemigo pisa cerca del fuego (`< 4.5`), el enemigo pasa a **`HUYENDO`** y retrocede alejándose de la fogata. Cuando ya está lejos (`>= 9.0`), espera en **`ACECHANDO`**.
2. **Captura (`GAME_OVER`):** fuera de zona segura, si `dist_player < 0.9`, el juego pasa a `"GAME_OVER"`.
3. **Persecución con tensión progresiva (`PERSIGUIENDO`):**
   - `speed = 2.6 + 0.30 * notes_collected` (el jugador corre a `6.0`, así que siempre puedes escapar, pero con más notas la presión sube).
   - `detect_radius = 14.0 + 2.5 * notes_collected` (a medida que juntas notas, te detecta desde más lejos).
   - Cambia entre las animaciones `enemy_walk` y `enemy_idle` y voltea su sprite con `scale.x` según si camina a izquierda o derecha.
4. **Reinicio (`reset_game`, tecla `R`):** devuelve al jugador a `(0, 0, 0)` (y sincroniza su AABB), al enemigo a `(8, 0, -8)`, restaura las 8 notas y vuelve a `game_state = "JUGANDO"`.

---

## 7. Cinemática con Curva de Bézier (`2.5 pts` — Hardcore) y HUD 2D

*Componente oficial de `Tarea3.pdf`: **Trayectorias Curvas (Bézier / Splines)** (Hardcore, 2.5 pts).*

### De dónde viene
- `bezierCurve(t, P0, P1, P2, P3)` copiada de [aux11/P1.py](file:///home/arre/Documents/GraficaT3/CC3501/auxiliares2026-1/aux11/P1.py#L54-L55).
- HUD 2D con `pyglet.text.Label` y `glDisable(GL_DEPTH_TEST)` copiado de [aux10/P4.py](file:///home/arre/Documents/GraficaT3/CC3501/auxiliares2026-1/aux10/P4.py#L191-L286).

### Cómo funciona en nuestro juego
1. **`update_cinematic()` ([slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L564-L576)):**
   - Al abrir el juego, `game_state` parte en `"CINEMATICA"` y avanza `cinematic_t` de `0.0` a `1.0` en 6 segundos (saltable con `SPACE`).
   - En cada frame evalúa la curva cúbica de Bézier:
     $$B(t) = (1-t)^3 P_0 + 3t(1-t)^2 P_1 + 3t^2(1-t) P_2 + t^3 P_3$$
     y asigna ese punto 3D a `top_camera.position`.
   - **Decisión clave de `P3`:** `P0 = [-10, 11.5, 13.5]` parte en una vista aérea del bosque, `P1` y `P2` curvan el recorrido por el aire, y **`P3 = [0.0, 4.5, 3.8]`** es exactamente la misma posición que usa `update_camera()` al jugar. Así, cuando `t` llega a `1.0`, la cámara engancha con el jugador **sin ningún salto brusco**.
2. **`init_hud()` y `draw_hud()` ([slender.py](file:///home/arre/Documents/GraficaT3/horrorGame/slender.py#L580-L701)):**
   - En `on_draw()` primero dibujamos el mundo 3D con `glEnable(GL_DEPTH_TEST)` y `world.draw()`, y después `draw_hud()` hace `glDisable(GL_DEPTH_TEST)` para dibujar los textos 2D encima.
   - Muestra subtítulos de historia durante la cinemática, el contador `"NOTAS: X / 8"`, el aviso `"ZONA SEGURA"` al entrar a una fogata, los controles abajo y las pantallas de `"PAUSA"`, `"VICTORIA"` y `"GAME OVER"`.

---

## 8. Resumen Rápido de Decisiones (ideal para el Video)

| En T2 / Auxiliares era... | En `ASHLIGHT - THE EIGHT NOTES` decidí hacer... | Por qué |
| :--- | :--- | :--- |
| Un solo `atlas.png` y cubos 3D (`shapes.Cube`) | Estilo 2.5D pixel art con varios sprite sheets y `GroundedSquare` (base en `y = 0`) | Para que todos los personajes, árboles y fogatas queden apoyados en el piso al escalar o inclinarlos `-36°` hacia la cámara |
| Animación estática (1 textura fija por enemigo en T2) | Lista de `Model` (uno por cuadro) intercambiando `world[nodo]["mesh"]` en `update()` + `cull_face=False` | Reutiliza el mismo enfoque simple de T2 sin shaders complejos, y `cull_face=False` permite girar sprites con `scale.x` negativo |
| En `textured_mesh_lit.frag` difusa `max(dot, 0)` y `discard < 0.5` | `abs(dot)` bilateral + `discard < 0.1` + `u_toggleLight` y `smoothstep` de T2 | Los planos 2D necesitan recibir luz por delante y detrás, y `discard` evita que los píxeles transparentes tapen objetos detrás en el Z-buffer |
| Mouse en modo exclusivo rotando cámara primera persona | Cursor libre con `np.arctan2(dx, dz)` rotando la `SpotLight` en 360° | En cámara 2.5D fija el jugador siempre está al centro de la pantalla, así la linterna sigue exactamente donde apuntas |
| `resolve_collision` en `aux10/P5.py` comparando `norm(d1)` vs `norm(d2)` | Comparar `pen_x` y `pen_z` por separado y empujar por el eje menor | Evita saltos en las esquinas de cajas rectangulares anchas (las casas) y desliza suave contra los muros |
| `bezierCurve` moviendo una pelota en `aux11/P1.py` | `bezierCurve` moviendo la cámara en una cinemática inicial hasta `P3 = [0, 4.5, 3.8]` | Muestra el bosque desde arriba al empezar y termina exactamente sobre el jugador sin corte brusco |
