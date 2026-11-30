# Guía Técnica y de Ingeniería Inversa — `T3Mine/` (CC3501)

Este documento es tu referencia de estudio personal. Para cada parte que hoy existe en `T3Mine/`, explica:
1. **Dónde está en el curso o en tu Tarea 2** (archivo y líneas exactas).
2. **Cómo funciona originalmente** esa pieza del framework docente.
3. **Qué adaptamos exactamente para `T3Mine/`, dónde y por qué.**

---

## 1. Arquitectura General y Game Loop (`t3.py` y `slender.py`)

### Fuente en el curso / T2
- [tarea2.py](file:///c:/Users/Diego/Desktop/GráficaT3/T2/T2-Resolución/tarea2.py#L18-L209) (plantilla base + tu `update()`).
- [invaders.py](file:///c:/Users/Diego/Desktop/GráficaT3/T2/T2-Resolución/invaders.py#L16-L265) (funciones modulares `init_controller`, `init_enemies`, `update_*`).

### Cómo funcionaba originalmente
- `Controller(Window)` hereda de `pyglet.window.Window` y guarda el estado global del juego (teclas presionadas como booleanos, tiempo `dt`, listas de objetos, pipeline y texturas).
- `clock.schedule_interval(update, 1 / 60)` llama a `update(dt)` 60 veces por segundo para mover objetos y llamar a `world.update()` (que recalcula las matrices de transformación del grafo).
- `@controller.event def on_draw()` limpia la pantalla, activa `GL_DEPTH_TEST` (Z-buffer para que lo cercano tape lo lejano) y `GL_BLEND` (transparencia alfa), y llama a `world.draw()`.

### Qué adaptamos en `T3Mine/` y por qué
- En [t3.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/t3.py#L20-L59):
  - Agregamos `self.up` y `self.down` además de `left`/`right`, porque ahora caminas en 2D sobre el plano XZ (no solo en X como la nave de T2).
  - Reemplazamos `self.atlas` (una sola textura) por un diccionario `self.textures = {}` cargado en `init_controller()` ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L14-L39)) con `GL_NEAREST` para mantener píxeles retro nítidos.
  - Quitamos `controller.set_exclusive_mouse(True)` para dejar libre el cursor del mouse y poder apuntar la linterna en 360°.
  - Movimos `glClearColor(...)` **antes** de `controller.clear()` en `on_draw()` ([t3.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/t3.py#L283-L284)), porque OpenGL usa el color configurado previamente cuando ejecuta `clear()`.

---

## 2. Primitivas y Pivotes (`myUtils/myShapes.py`)

### Fuente en el curso / T2
- [T3Mine/utils/shapes.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/utils/shapes.py#L51-L73) (`Square`), usado en auxiliares como [aux8/p2.py](file:///c:/Users/Diego/Desktop/GráficaT3/CC3501/auxiliares2026-1/aux8/p2.py#L111-L118) (`"rug"`).

### Cómo funcionaba originalmente
`shapes.Square` define un cuadrado de `1×1` **parado en el plano XY (`z = 0`)** con su origen local `(0, 0, 0)` en el **centro**:
```python
'position': [
    -0.5, -0.5, 0.0,   # vértice 0: abajo-izq
     0.5, -0.5, 0.0,   # vértice 1: abajo-der
     0.5,  0.5, 0.0,   # vértice 2: arriba-der
    -0.5,  0.5, 0.0],  # vértice 3: arriba-izq
'indices': [0, 1, 2,  2, 3, 0]  # 2 triángulos en sentido antihorario (CCW)
```
Toda rotación y escalado en `SceneGraph` ocurre alrededor del origen local `(0, 0, 0)` del mesh.

### Qué adaptamos en `T3Mine/` y por qué
Creamos [myUtils/myShapes.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/myUtils/myShapes.py) (dejando `utils/shapes.py` original intacto) con **solo 2 primitivas**:
1. **`Square` (copiado igual):** lo usamos para el piso `"ground"` porque queremos el terreno centrado en `(0, 0, 0)`. Como nace vertical en XY, le aplicamos `rotation=[-np.pi / 2, 0.0, 0.0]` para acostarlo horizontal en XZ (`y = 0`) y `scale=[60.0, 60.0, 1.0]`. Al rotarlo `-90°` en X, su normal `(0, 0, 1)` pasa a `(0, +1, 0)` (mira hacia arriba) y el culling no lo descarta.
2. **`GroundedSquare` (adaptación):** corre `y` de `[-0.5, 0.5]` a **`[0.0, 1.0]`**:
   ```python
   'position': [
       -0.5, 0.0, 0.0,
        0.5, 0.0, 0.0,
        0.5, 1.0, 0.0,
       -0.5, 1.0, 0.0]
   ```
   - **Por qué:** así el origen `(0, 0, 0)` queda en los **pies/base** del sprite. Al poner cualquier entidad en `position=[x, 0.0, z]`, escalarla en altura o inclinarla `-36°` hacia la cámara (`rotation=[-np.radians(36), 0, 0]`), sus pies siguen clavados exactamente en `y = 0` y nada queda enterrado bajo el piso.

---

## 3. Texturas, Coordenadas UV y Animaciones (`slender.py` y `t3.py`)

### Fuente en el curso / T2
- `get_atlas_uv()` en [invaders.py](file:///c:/Users/Diego/Desktop/GráficaT3/T2/T2-Resolución/invaders.py#L269-L290) y [aux6/P2-AB.py](file:///c:/Users/Diego/Desktop/GráficaT3/CC3501/auxiliares2026-1/aux6/P2-AB.py#L45-L55).
- Carga de texturas con volteo vertical en [T3Mine/grafica/textures.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/grafica/textures.py#L47-L48):
  ```python
  if flip_top_bottom:
      image = image.transpose(Image.FLIP_TOP_BOTTOM)
  ```
- Subida a GPU de un `Model` en [T3Mine/utils/drawables.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/utils/drawables.py#L87-L115).

### Cómo funcionaba originalmente
En la T2 había un solo `atlas.png` donde todos los sprites medían `11×8` píxeles, y `get_atlas_uv(xoffset, yoffset, atlas)` dividía `11 / atlas.width` y `8 / atlas.height` para entregar las 4 esquinas UV `[u0, v0, u1, v0, u1, v1, u0, v1]` de una celda y guardarlas fijas dentro de un `Model`.

Además, como `textures.py` aplica `FLIP_TOP_BOTTOM`, en OpenGL `v = 0` siempre queda en la **fila inferior** de la imagen y `v = 1` en la **fila superior**.

### Qué adaptamos en `T3Mine/` y por qué
1. **Preprocesamiento de sprite sheets (`player_sheet.png` y `enemy_sheet.png`):**
   - Los PNG originales (`The Dark Warden 97x32.png` y `Summoner 46x 44.png`) tenían espacio transparente lateral para animaciones de ataque, dejando al personaje descentrado. Eso hacía que al voltear el sprite con `scale.x` negativo saltara hacia el costado.
   - Recortamos con Pillow dos hojas limpias con solo las 2 filas que usas (**Idle** arriba = `gl_row 1`, **Walk/Move** abajo = `gl_row 0`):
     - `player_sheet.png` (`288×64`, `12×2` celdas de `24×32` centradas).
     - `enemy_sheet.png` (`144×88`, `6×2` celdas de `24×44` centradas).
2. **`get_sprite_uv(col, gl_row, cols, rows)`** ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L237-L246)):
   - Es algebraicamente idéntica a `get_atlas_uv` (porque `sizex / (cols * sizex) = 1 / cols`), pero sirve para cualquier PNG sin importar cuántos píxeles mida cada celda (`12×2`, `6×2`, `16×4`, `12×1`, `14×25`, `11×7`).
3. **`crear_animacion(cols, rows, gl_row, num_frames, pipeline)`** ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L249-L261)):
   - Crea una lista de `Model` (uno por cuadro) igual que creabas `red_enemy_mesh` en la T2, **llamando explícitamente a `m.init_gpu_data(pipeline)`**.
   - **Por qué hace falta `m.init_gpu_data(pipeline)`:** el `SceneGraph` solo llama a `init_gpu_data` sobre el *primer* `mesh` pasado a `add_node()`. Como en `update()` vamos cambiando `world["player"]["mesh"] = frames[idx]`, todos los cuadros de la lista deben estar subidos a GPU de antemano.
4. **`cull_face=False` en billboards:**
   - En [drawables.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/utils/drawables.py#L116-L123), `Model.draw()` activa `GL_CULL_FACE` por defecto (oculta triángulos en sentido horario). Al girar un sprite con `scale.x` negativo, los triángulos se espejan a horario; `cull_face=False` evita que el personaje desaparezca al mirar a la izquierda.

---

## 4. Cámara 2.5D y Movimiento WASD (`slender.py` y `t3.py`)

### Fuente en el curso / T2
- `FreeCamera` en [T3Mine/utils/camera.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/utils/camera.py#L54-L77).
- `MyCam(FreeCamera)`, `update_ship()` y `update_camera()` en [invaders.py](file:///c:/Users/Diego/Desktop/GráficaT3/T2/T2-Resolución/invaders.py#L164-L306).

### Cómo funcionaba originalmente
- `FreeCamera` calcula su vector `forward` a partir de `yaw` (por defecto `-pi/2`, mirando hacia `-Z`) y `pitch`, y construye `lookAt(position, position + forward, up)`.
- En `camera.py` (líneas 4–5), `Camera` inicializa `width = 640, height = 640` por defecto.
- En la T2, `update_ship()` solo movía `position[0]` con `np.clip`, y `update_camera()` ponía `ship_camera.position = ship_position + np.array([0, 2, 2.3])`.

### Qué adaptamos en `T3Mine/` y por qué
- **`top_camera`** ([t3.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/t3.py#L61-L65)):
  - Reutilizamos `MyCam` sin modificar `utils/camera.py`.
  - Fijamos `top_camera.pitch = -np.radians(50.0)` y posición relativa `[0.0, 4.5, 3.8]` detrás del jugador (`4.5 / 3.8 ≈ tan(50°)` → el jugador cae justo en el centro exacto de la pantalla).
  - Llamamos `top_camera.resize(WIDTH, HEIGHT)` para que la matriz de perspectiva use la proporción `1366/768` de tu ventana en vez del `640/640` por defecto (sin eso los sprites se estiran horizontalmente).
- **`update_player()`** ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L190-L209)):
  - Extiende tu `update_ship()` a los ejes `X` y `Z`, normalizando el vector dirección (`direction /= norm`, igual que `MyCam.time_update`) para que caminar en diagonal no sea más rápido, y multiplicando por `controller.dt` para velocidad independiente de los FPS.

---

## 5. Grafo de Escena y Optimización (`myUtils/mySceneGraph.py` e `init_mapa`)

### Fuente en el curso / T2
- [T3Mine/utils/scene_graph.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/utils/scene_graph.py) (código docente).
- Grafo por grupos padre/hijo visto en [aux7/P2.py](file:///c:/Users/Diego/Desktop/GráficaT3/CC3501/auxiliares2026-1/aux7/P2.py#L94-L165).

### Cómo funciona `SceneGraph` por dentro
Usa `networkx.DiGraph`:
- `update()` recorre el árbol en profundidad (`edge_dfs`) multiplicando `M_hijo_mundo = M_padre_mundo @ M_local`. Por eso, al colgar `campfire_light_0` bajo `campfire_0`, la luz hereda automáticamente la posición de la fogata.
- `draw()` hace **una sola pasada `edge_dfs`** en el orden en que los nodos fueron agregados:
  - Si un nodo tiene `light`, sube sus uniforms al shader y hace `continue`.
  - Si tiene `mesh`, sube `u_material`, bindea la textura, sube `u_model` y llama `mesh.draw()`.
  - **Consecuencia clave:** agregamos `night_light`, `flashlight` y `campfires` **antes** que `ground`, `houses`, `notes`, `trees` y `enemy` para que todas las luces ya estén actualizadas en el shader antes de dibujar el mapa.

### Qué optimizamos en [myUtils/mySceneGraph.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/myUtils/mySceneGraph.py) y por qué
Al poblar el mapa con ~48 nodos, el `utils/scene_graph.py` docente caía a **~18.2 FPS (`54.89 ms/frame`)** por dos fallos internos:

1. **Reinicialización de VBOs en `add_node()`** ([líneas 42–45](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/myUtils/mySceneGraph.py#L42-L45)):
   ```python
   # Antes (docente): recreaba el buffer en GPU en cada uno de los 24 árboles y 8 notas
   mesh.init_gpu_data(pipeline)

   # Después (mySceneGraph): lo sube UNA sola vez y todos los nodos lo comparten
   if mesh.gpu_data is None:
       mesh.init_gpu_data(pipeline)
   ```
2. **Subida redundante de la cámara en `draw()`** ([líneas 122–125](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/myUtils/mySceneGraph.py#L122-L125) y [190–199](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/myUtils/mySceneGraph.py#L190-L199)):
   - Antes, adentro del `for` de los 48 nodos, llamaba en **cada vuelta** a `current_pipeline.use()`, `camera.get_view()` (`tr.lookAt`) y `camera.get_projection()` (`tr.perspective`).
   - Ahora calcula `view_mat` y `proj_mat` **una sola vez antes del `for`** y solo llama `use()` + sube ambas matrices cuando cambia el pipeline (reseteando `active_pipeline = None` tras procesar luces).
   - **Ganancia medida:** bajó de **54.89 ms (~18.2 FPS)** a **24.42 ms (~41.0 FPS)** — **2.25× más rápido** dejando `utils/scene_graph.py` original intacto.

---

## 6. Iluminación Múltiple Simultánea y Linterna 360° (`tarea3.frag`, `slender.py` y `t3.py`)

### Fuentes en el curso / T2
- **Shader base:** [T3Mine/shaders/textured_mesh_lit.frag](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/shaders/textured_mesh_lit.frag) (idéntico a `auxiliares2026-1/aux10/shaders/phong.frag`).
- **Tu foco y toggle `F`:** [T2/T2-Resolución/tarea2.frag](file:///c:/Users/Diego/Desktop/GráficaT3/T2/T2-Resolución/tarea2.frag#L12-L82).
- **Uso de las 3 clases de luz en `SceneGraph`:**
  - `DirectionalLight` + `Material`: [aux10/P5.py](file:///c:/Users/Diego/Desktop/GráficaT3/CC3501/auxiliares2026-1/aux10/P5.py#L297-L307).
  - Múltiples `PointLight` en el grafo: [aux8/p2.py](file:///c:/Users/Diego/Desktop/GráficaT3/CC3501/auxiliares2026-1/aux8/p2.py#L81-L97).
  - `SpotLight`: [aux9_Spotlights.py](file:///c:/Users/Diego/Desktop/GráficaT3/CC3501/auxiliares2024-1/aux9_Spotlights.py#L105-L112).

### Cómo funciona el sistema de luces del curso por dentro
`mySceneGraph.py` (copia del docente) ya tiene programado el enlace automático con `shaders/textured_mesh_lit.frag`:
- Cada `DirectionalLight` rellena `u_dirLight.{direction, ambient, diffuse, specular}`.
- Cada `PointLight` incrementa `u_numPointLights` y rellena `u_pointLights[i].{position, ambient, diffuse, specular, constant, linear, quadratic}`.
- Cada `SpotLight` incrementa `u_numSpotLights` y rellena `u_spotLights[i]` incluyendo `direction`, `cutOff` y `outerCutOff`.
- Cada nodo con malla debe tener `material=Material(...)` para rellenar `u_material.*`.

En `textured_mesh_lit.frag`, tanto `computePointLight` como `computeSpotLight` aplican la **atenuación cuadrática física**:

$$\text{attenuation} = \frac{1.0}{k_c + k_l \cdot d + k_q \cdot d^2}$$

donde $d = \|\text{light.position} - \text{fragPos}\|$. A mayor $k_q$ (`quadratic`), la luz muere más rápido con la distancia (en fogatas usamos `constant=1.0, linear=0.14, quadratic=0.05` para un halo cálido compacto; en la linterna `constant=1.0, linear=0.09, quadratic=0.025` para mayor alcance).

### Los 4 cambios exactos hechos en [T3Mine/tarea3.frag](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/tarea3.frag) respecto a `textured_mesh_lit.frag`

| # | En `shaders/textured_mesh_lit.frag` (curso) | En tu `tarea3.frag` | Por qué se cambió |
| :-: | :--- | :--- | :--- |
| **1** | No tenía toggle de linterna | `uniform bool u_toggleLight = true;` y `if (u_toggleLight && u_numSpotLights > 0 ...)` | Exactamente tu lógica de `tarea2.frag` para prender/apagar la linterna con la tecla `F`. |
| **2** | `float theta = dot(lightDir, normalize(light.direction));` con `clamp(...)` (nota: `lightDir` apuntaba *hacia* la luz, al revés de la dirección física del foco) | `vec3 lightToFragment = normalize(fragPos - light.position);`<br>`float angle = dot(lightToFragment, normalize(light.direction));`<br>`float intensity = smoothstep(light.outerCutOff, light.cutOff, angle);` | Es **literal tu fórmula de `tarea2.frag`**: ahora `light.direction` apunta en el mismo sentido físico que sale la luz y `smoothstep` suaviza los bordes del cono. |
| **3** | `float diff = max(dot(normal, lightDir), 0.0f);` en `PointLight` y `SpotLight` | `float diff = abs(dot(normal, lightDir));` | Los billboards son planos 2D con una sola normal hacia `+Z`. Con `max(..., 0.0)`, si una fogata o la linterna quedaba detrás de un árbol (`z` menor), el producto punto daba negativo y el árbol se veía totalmente negro. `abs(dot)` ilumina ambas caras del plano en 360°. |
| **4** | `if (texel.a < 0.5) discard;` | `if (texel.a < 0.1) discard;` | Mantiene el umbral de transparencia `0.1` especificado para el proyecto, descartando los píxeles vacíos antes de escribir en el Z-buffer. |

### Cómo funciona el apuntado 360° con el mouse (`update_lights` en [slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L216-L232))
1. En `mySceneGraph.py` ([línea 102](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/myUtils/mySceneGraph.py#L102)), `get_forward(node)` rota el vector `[0, 0, 1]` con `rotationZ @ rotationY(yaw) @ rotationX(rx)`. Eso produce `[sin(yaw)*cos(rx), -sin(rx), cos(yaw)*cos(rx)]`.
2. Como `top_camera` sigue al jugador con offset `[0, 4.5, 3.8]` y `pitch = -50°`, el jugador proyecta justo en el **centro de la pantalla `(width/2, height/2)`**.
3. Entonces, al mover el mouse (`on_mouse_motion`), el vector en pantalla desde el jugador al cursor es:
   ```python
   dx = controller.mouse_x - controller.width / 2.0
   dz = -(controller.mouse_y - controller.height / 2.0)  # +Y en pantalla es -Z en el mundo
   yaw = float(np.arctan2(dx, dz))
   ```
   Como `arctan2(dx, dz)` entrega el ángulo completo en $[-\pi, \pi]$, `sin(yaw)` apunta en `dx` y `cos(yaw)` apunta en `dz` → **360° exactos**.
4. Ponemos `rotation = [0.18, yaw, 0.0]` (esos `0.18 rad ≈ 10°` en X inclinan el haz un poco hacia abajo para iluminar bien el suelo delante tuyo).
5. **Por qué `"flashlight"` se cuelga de `"root"` y no como hija directa de `"player"`:** el nodo `"player"` tiene `scale.x = ±1` (al girar izq/der) y `rotation.x = -36°` (inclinación del billboard). Si la linterna heredara esa matriz del padre, al mirar a la izquierda el haz se invertiría y apuntaría hacia el cielo/suelo en ángulo raro. Sincronizar `world["flashlight"]["position"] = player_pos + [0, 0.9, 0]` evita ese problema con 1 sola línea.

---

## 7. Colisiones AABB y Recolección de 8 Notas (`slender.py` y `t3.py`)

### Fuentes en el curso / T2
- **Motor de colisiones docente:** [T3Mine/utils/colliders.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/utils/colliders.py) (`AABB` y `CollisionManager`, sin modificar).
- **Resolución de empuje por mínima penetración:** `MyCam.resolve_collision` en `CC3501/auxiliares2026-1/aux10/P5.py` (líneas 96–119, también embebido en `PLAN.md`).
- **Ocultado de entidades recolectadas/destruidas:** `scale = [0, 0, 0]` de tu `invaders.py` (Tarea 2).

### Cómo funcionaba originalmente en `utils/colliders.py` y `aux10/P5.py`
1. `AABB(name, min, max)` guarda un tamaño local (`minSize`, `maxSize`) y al llamar `set_position(pos)` desplaza la caja a `min = pos + minSize` y `max = pos + maxSize`.
2. `detect_collision_with_aabb(other)` prueba solapamiento simultáneo en los 3 ejes (`X`, `Y`, `Z`).
3. `CollisionManager` almacena todas las cajas; `check_collision("player")` retorna la lista de nombres de todos los obstáculos con los que se solapa `"player"`.
4. En `aux10/P5.py`, para sacar al jugador del obstáculo se calculaban las dos distancias de salida opuestas:
   ```python
   d1 = collider.min - self.collider.max   # vector de salida hacia el lado negativo (-X, -Y, -Z)
   d2 = collider.max - self.collider.min   # vector de salida hacia el lado positivo (+X, +Y, +Z)
   ```
   Luego `aux10/P5.py` elegía entre el vector `d1` completo o `d2` completo comparando `norm(d1) < norm(d2)`, y tomaba el eje de menor `abs(dist[i])`.

### Qué adaptamos en `T3Mine/` y por qué
1. **`init_colliders(controller)`** ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L186-L209)):
   - Registra `player` (`±0.35` en XZ, `y` en `[0, 1.4]`), los 24 troncos de árbol (`±0.45`, más angosto que la copa para poder pasar bajo el follaje) y las 2 casas (`[-hx, 0, -hz]` a `[hx, 2*hy, 0.25]`).
   - **Por qué `z_max = 0.25` en casas:** las casas son billboards `GroundedSquare` inclinados `-40°` hacia `-Z` (su puerta/base apoya en `z = 0` y su techo cae hacia `-Z`). Dejar el frente en `+0.25` hace que el jugador se detenga justo en la fachada y no ante un muro invisible adelantado.
2. **`resolve_collisions(world, controller)`** ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L238-L275)):
   - Se llama en `t3.py` justo después de `update_player()` y **antes** de `update_camera()` / `update_lights()` para evitar que la cámara o la linterna vibren al chocar contra un tronco o muro.
   - **Mejora importante respecto a `aux10/P5.py` (esquinas de cajas rectangulares):** en `aux10/P5.py` comparar `norm(d1) < norm(d2)` funciona en cubos `1×1×1`, pero en una casa rectangular ancha (`5.0 × 1.25`), si entras rozando la esquina frontal-izquierda (`+Z` pequeño, `-X` grande), `norm(d1)` puede ser menor que `norm(d2)` y teletransportarte lateralmente en `X` en vez de empujarte suavemente por `+Z`.
   - Solución en 2 líneas usando exactamente los mismos `d1` y `d2`: elegir el signo más corto **por cada eje de forma independiente** y luego empujar por el eje menor:
     ```python
     pen_x = d1[0] if abs(d1[0]) < abs(d2[0]) else d2[0]
     pen_z = d1[2] if abs(d1[2]) < abs(d2[2]) else d2[2]
     ```
   - Así el jugador se desliza limpiamente por las paredes y esquinas de cualquier casa o árbol sin teletransportes, y además solo resolvemos en el plano horizontal `(X, Z)` (sin empujarlo hacia el cielo en `Y`).
3. **`update_notes(world, controller)`** ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L278-L304)):
   - Anima cada nota no recogida con levitación senoidal `y = 0.25 + 0.12 * sin(time * 3 + i)` para que destaque al iluminarla.
   - Mide la **distancia euclidiana** en el plano XZ: `np.linalg.norm(player_xz - note_xz) < 1.2`.
   - Al recogerla: marca `collected = True`, oculta el nodo con `scale = [0, 0, 0]` (idéntico a tu T2), incrementa `controller.notes_collected` y al llegar a `8/8` cambia `controller.game_state = "VICTORIA"` (congelando el movimiento del jugador).

---

## 8. IA del Summoner, Zonas Seguras en Fogatas y Reinicio (`slender.py` y `t3.py`)

### Fuentes y nivel de procedencia
- **Animación y espejado horizontal (`enemy_idle` / `enemy_walk`, `scale.x`):** mismo patrón de Nivel 1 (`crear_animacion` + `update_player`) adaptado desde tu Tarea 2.
- **Distancias euclidianas (`np.linalg.norm`):** matemática vectorial estándar usada en todo `CC3501` (`utils/colliders.py`, `aux10/P5.py`).
- **Máquina de estados finitos (`update_enemy`) y `reset_game`:** lógica de juego de Nivel 3 (Política IS), mantenida en funciones simples al estilo `invaders.py`.

### Cómo funciona `update_enemy()` ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L308-L398))
En cada frame mientras `game_state == "JUGANDO"`, evalúa las distancias euclidianas en el plano XZ en orden de prioridad:
1. **Repulsión de fogatas (Zonas Seguras):**
   - Si el jugador está dentro de `safe_radius = 4.0` de cualquiera de las 3 fogatas, se marca `controller.in_safe_zone = True`.
   - Si el Summoner entra dentro de `safe_radius + 0.5` (`4.5`) de alguna fogata, o si el jugador está en zona segura y el Summoner está a menos de `9.0` unidades de esa fogata, cambia a **`HUYENDO`** y retrocede por el vector normalizado `enemy_xz - cf_xz` (`speed * 1.15`). Si ya está lejos (`>= 9.0`), espera en **`ACECHANDO`** en la oscuridad.
2. **Captura (`GAME_OVER`):**
   - Fuera de zona segura, si `‖player_xz - enemy_xz‖ < 0.9`, cambia `controller.game_state = "GAME_OVER"` y detiene la partida.
3. **Persecución con tensión progresiva (`PERSIGUIENDO` vs `ACECHANDO`):**
   - `speed = 2.6 + 0.30 * notes_collected` (el jugador corre a `6.0`, así que siempre es justo pero cada nota aumenta la presión).
   - `detect_radius = 14.0 + 2.5 * notes_collected` (al inicio puedes evitarlo a distancia; con más notas te detecta desde casi todo el bosque).
   - Si se mueve, cambia `world["enemy"]["mesh"]` a `enemy_walk` y ajusta `scale.x` según el signo de `move_xz[0]`; si está quieto en `ACECHANDO`, muestra `enemy_idle`.

### Cómo funciona `reset_game()` ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L401-L426))
Al presionar la tecla **`R`** (`on_key_press` en [t3.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/t3.py#L243-L245)), devuelve al jugador a `(0, 0, 0)` (sincronizando su AABB en `collision_manager`), al Summoner a `(8, 0, -8)`, restaura las 8 notas (`collected = False`, escala `[0.75, 0.75, 1.0]`) y deja `notes_collected = 0` y `game_state = "JUGANDO"`.

---

## 9. Cinemática Inicial con Curva de Bézier 3D y HUD 2D (`slender.py` y `t3.py`)

### Fuentes en el curso (`auxiliares2026-1`)
- **Curva de Bézier cúbica 3D:** `bezierCurve(t, P0, P1, P2, P3)` en `CC3501/auxiliares2026-1/aux11/P1.py` (líneas 54–55 y 156–183).
- **HUD 2D sobre escena 3D:** `pyglet.text.Label` + `glDisable(GL_DEPTH_TEST)` tras `world.draw()` en `CC3501/auxiliares2026-1/aux10/P4.py` (líneas 191–200 y 280–286).

### Cómo funcionaban originalmente en el curso
1. En `aux11/P1.py`, la función `bezierCurve(t, P0, P1, P2, P3)` evalúa la fórmula cúbica de Bernstein para un parámetro $t \in [0, 1]$:
   $$B(t) = (1-t)^3 P_0 + 3t(1-t)^2 P_1 + 3t^2(1-t) P_2 + t^3 P_3$$
   En el auxiliar avanzaban `t += dt * velocidad` y asignaban el punto 3D resultante a `world["pelota"]["position"]`.
2. En `aux10/P4.py`, creaban una etiqueta `pyglet.text.Label(...)` y en `on_draw()` primero dibujaban la escena 3D con `glEnable(GL_DEPTH_TEST)` y `world.draw()`, y luego desactivaban el Z-buffer (`glDisable(GL_DEPTH_TEST)`) para dibujar el texto 2D encima.

### Qué adaptamos en `T3Mine/` y por qué
1. **`bezierCurve()` y `update_cinematic()`** ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L435-L464)):
   - Copiamos `bezierCurve` tal cual de `aux11/P1.py` y aplicamos el resultado a **`top_camera.position`** durante los primeros 6 segundos (`game_state == "CINEMATICA"`, avanzando `cinematic_t += dt / 6.0`).
   - Elegimos 4 puntos de control 3D:
     - `P0 = [-10.0, 11.5, 13.5]`: plano aéreo amplio sobre el bosque, fogatas y casa.
     - `P1 = [12.0, 9.5, 4.0]` y `P2 = [5.0, 6.0, 10.5]`: curva en arco que barre la escena hacia la derecha y baja progresivamente.
     - `P3 = [0.0, 4.5, 3.8]`: coincide exactamente con el offset de `update_camera()`, por lo que al llegar `t = 1.0` la transición a `"JUGANDO"` es continua sin saltos.
   - Al inicializar `t3.py`, llamamos `update_cinematic(top_camera, controller)` con `dt = 0` para que el primer cuadro ya parta en `P0` sin parpadeo. Presionar **`SPACE`** salta directo a `"JUGANDO"`.
   - Cumple el componente **Hardcore (`+2.5 pts`)** *"Trayectorias Curvas (Bézier / Splines)"* de `Tarea3.pdf`.
2. **`init_hud()` y `draw_hud()`** ([slender.py](file:///c:/Users/Diego/Desktop/GráficaT3/T3Mine/slender.py#L467-L586)):
   - Reutiliza el mismo patrón de `aux10/P4.py` (`pyglet.text.Label` + `glDisable(GL_DEPTH_TEST)` tras `world.draw()`).
   - Muestra subtítulos de lore en 3 fases durante `"CINEMATICA"` + aviso `"Presiona SPACE para saltar"`; durante `"JUGANDO"` muestra `"NOTAS: X / 8"`, controles abajo y `"ZONA SEGURA"` cuando `controller.in_safe_zone` es `True`; y carteles centrales en `"PAUSA"`, `"VICTORIA"` y `"GAME OVER"`.

---

## 10. Checklist Rápido para Defensa Oral / Corrección

- **¿Cómo logras múltiples luces simultáneas?** `DirectionalLight` (noche) + `SpotLight` (linterna 360° móvil) + 3 `PointLight` (fogatas fijas con flicker) + `PointLight` halo cercano al jugador, todas evaluadas en el mismo `main()` de `tarea3.frag` y gestionadas por `SceneGraph`.
- **¿Cómo funciona la atenuación cuadrática?** Fórmula `1.0 / (constant + linear * d + quadratic * d^2)` calculada por fragmento en `computePointLight` y `computeSpotLight` a partir de `length(light.position - fragPos)`.
- **¿Cómo detectas y resuelves colisiones?** Con `CollisionManager` y `AABB` de `utils/colliders.py` (detección discreta en árboles y casas) + respuesta por eje de mínima penetración en XZ (`pen_x` vs `pen_z`), y distancia euclidiana (`np.linalg.norm`) para recolectar las 8 notas.
- **¿Por qué usaste `discard` además de `GL_BLEND`?** Porque con `GL_DEPTH_TEST` activo, un píxel con `alpha = 0` igual escribiría en el Z-buffer y taparía árboles o enemigos que estén detrás; `discard` evita que ese fragmento escriba color **ni** profundidad.
- **¿Qué optimizaste en `mySceneGraph.py`?** Evitar reinicializar VBOs en `add_node()` cuando un `Model` ya está en GPU (`if mesh.gpu_data is None`) y sacar `get_view()` / `get_projection()` / `pipeline.use()` fuera del bucle por nodo en `draw()`, pasando de 18.2 a 41.0 FPS.
