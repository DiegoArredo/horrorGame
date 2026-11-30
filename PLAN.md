# PLAN.md — Hoja de Ruta y Referencias del Curso (`T3Mine`)

Meta: **7.0 (nota máxima)** en Tarea 3 CC3501 ("Slender?": Survival Horror 2.5D Pixel Art).

## 1. Desglose de Pauta (7.0 pts)

| Estado | Ítem de Pauta | Pts | Implementación en `T3Mine/` |
| :---: | :--- | :---: | :--- |
| ✅ | **Sprite Sheets + Animación UV** | **1.0** | `player_sheet.png` (12×2), `enemy_sheet.png` (6×2), `Custom Fires-Mild.png` (12×1) con `get_sprite_uv` + `crear_animacion` |
| ✅ | **Mapa Procedural + Scene Graph Jerárquico** | **1.0** | `myUtils/mySceneGraph.py`, `myUtils/myShapes.py`, `init_mapa()` (3 fogatas, 2 casas, 8 notas, 24 árboles) |
| ✅ | **Múltiples Tipos de Luz Simultáneos** | **2.0** | `DirectionalLight` (`night_light`) + `SpotLight` 360° con mouse (`flashlight`, tecla `F`) + 3 `PointLight` en fogatas + `PointLight` halo cercano (`player_light`) |
| ✅ | **Atenuación Cuadrática Física** | **1.5** | `1.0 / (kc + kl*d + kq*d^2)` en `tarea3.frag` para linterna, halo y fogatas |
| ⬜ | **Colisiones AABB + Distancias Euclidianas** | **1.5** | **Etapa C:** `utils/colliders.py` + empuje mínima penetración (`aux10/P5.py`) + recolección 8 notas |
| ⬜ | **IA Summoner + Zonas Seguras + Reinicio** | *Core* | **Etapa D:** Estados `ACECHANDO` / `PERSIGUIENDO` / `HUYENDO` / `GAME_OVER` + tecla `R` |
| ⬜ | **Cinemática Bézier + HUD 2D + Audio** | *Extras* | **Etapas E y F:** `bezierCurve` (`aux11/P1.py`), `pyglet.text.Label` (`aux10/P4.py`), `pyglet.media` |

---

## 2. Arquitectura Actual (`T3Mine/`)

- **`t3.py`**: Ventana `Controller` (1366×768), `SceneGraph`, creación de mallas/animaciones, grafo de escena (luces primero, luego geometría), eventos teclado/mouse y loop `update(dt)`.
- **`slender.py`**: Carga de texturas (`GL_NEAREST`), `get_sprite_uv`, `crear_animacion`, `buscar_pos`, `init_mapa`, `init_lights`, `update_player`, `update_camera`, `update_flashlight` (yaw 360° con `np.arctan2(mouse_x - W/2, -(mouse_y - H/2))`), `update_campfires` (flicker + animación llamas).
- **`myUtils/myShapes.py`**: Solo `Square` (piso) y `GroundedSquare` (base en `y = 0..1`, `x = -0.5..0.5`).
- **`myUtils/mySceneGraph.py`**: Copia de `utils/scene_graph.py` con 2 mejoras marcadas `# [T3]` (evita reinicializar VBOs si `mesh.gpu_data is not None`; calcula `view_mat`/`proj_mat` una vez por frame y solo cambia pipeline cuando cambia). Subió FPS de ~18.2 a ~41.0.
- **`tarea3.vert` / `tarea3.frag`**: Comentarios 100% ASCII. `tarea3.frag` combina `shaders/textured_mesh_lit.frag` + `u_toggleLight` y `smoothstep` de T2 + `abs(dot(...))` bilateral para billboards + `if (texel.a < 0.1) discard;`.
- **Assets recortados y centrados (`assets/textures/`)**:
  - `player_sheet.png`: `288×64`, `12×2` celdas de `24×32` (fila GL 1 = Idle, fila GL 0 = Walk).
  - `enemy_sheet.png`: `144×88`, `6×2` celdas de `24×44` (fila GL 1 = Idle, fila GL 0 = Move).
  - `Pre-built house 1.png` (no usar `house 2` ni `house 3` porque traen suelo gris horneado).

### Grafo de Escena Actual (Orden de Inserción)
```text
root
├── night_light      (DirectionalLight noche casi negra)
├── flashlight       (SpotLight blanca 360° apuntada con mouse, toggle F)
├── player_light     (PointLight halo corto siguiendo al jugador)
├── campfires
│   └── campfire_i
│       ├── campfire_light_i   (PointLight naranja acotada con flicker)
│       └── campfire_sprite_i  (GroundedSquare animado 12x1)
├── player           (GroundedSquare animado Idle/Walk, rotX -36°, scale.x ±1)
├── ground           (Square 64x64 rotado -90° en X)
├── houses           (house_0 .. house_1, rotX -40°)
├── notes            (note_0 .. note_7, 16x16 spritesheet fila GL 15)
├── trees            (tree_0 .. tree_23, rotX -36°)
└── enemy            (GroundedSquare Summoner Idle/Walk, rotX -36°)
```

---

## 3. Checklist de Etapas

- [x] **Etapa A — Mapa Procedural y Limpieza T2:** Limpieza de Space Invaders en `slender.py`, `buscar_pos()`, `init_mapa()` (3 fogatas animadas, 2 casas, 8 notas, 24 árboles) y optimización `myUtils/mySceneGraph.py`.
- [x] **Etapa B — Iluminación Múltiple + Linterna 360° + Halo Jugador:** `tarea3.frag` (ASCII puro), `night_light`, `flashlight` 360° con mouse y `F`, 3 `PointLight` en fogatas con atenuación cuadrática y parpadeo, `player_light` halo corto. *(Pendiente menor: agregar 1 línea de `player_light` a `README.txt` al cerrar Etapa C).*
- [ ] **Etapa C — Colisiones AABB (Árboles y Casas) + Recolección de 8 Notas (`1.5 pts`):**
  - Usar `utils/colliders.py` (`CollisionManager`, `AABB`) + resolución por mínima penetración de `aux10/P5.py` (ver Sección 4.1).
  - AABB para jugador, tronco de cada árbol (`±0.45`) y base de cada casa. Empuje solo en ejes X y Z (`resolve_collisions`).
  - `update_notes`: flotación senoidal en Y + distancia euclidiana `< 1.2` para recoger (`collected = True`, `scale = [0, 0, 0]`, `controller.notes_collected += 1`, `game_state = "VICTORIA"` al llegar a `8`).
  - Actualizar `README.txt` (incluyendo mención a `player_light` de Etapa B) y `explicacion.md`.
  - Commit sugerido: `feat(colisiones): agrega colisiones AABB en arboles/casas y recoleccion de 8 notas`
- [ ] **Etapa D — IA del Summoner (Slenderman) + Zonas Seguras + Reinicio (`R`):**
  - Máquina de estados finitos simple en `update_enemy`:
    - `ACECHANDO` → `PERSIGUIENDO` (cambia a `enemy_walk`, voltea `scale.x`, velocidad escala con `notes_collected`).
    - `HUYENDO` cuando el jugador entra al radio seguro (`<= 4.0`) de alguna fogata (`controller.in_safe_zone = True`) o el enemigo se acerca demasiado a una fogata.
    - `GAME_OVER` si distancia euclidiana al jugador `< 0.9`.
  - Tecla `R` para reiniciar partida (jugador, enemigo, notas, `notes_collected`, `game_state`).
  - Actualizar `README.txt` y `explicacion.md`.
  - Commit sugerido: `feat(ia): agrega maquina de estados de Summoner, zonas seguras en fogatas y reinicio`
- [ ] **Etapa E — Cinemática Inicial (Curva de Bézier) + HUD 2D:**
  - Estado inicial `"CINEMATICA"` (~6s, saltable con `SPACE`) moviendo `top_camera` con `bezierCurve` de `aux11/P1.py` (ver Sección 4.2).
  - HUD con `pyglet.text.Label` de `aux10/P4.py` (ver Sección 4.3), dibujado tras `world.draw()` con `glDisable(GL_DEPTH_TEST)`: `"NOTAS: X / 8"`, `"ZONA SEGURA"`, textos de lore en cinemática y pantallas `VICTORIA` / `GAME OVER (Presiona R para reintentar)`.
  - Actualizar `README.txt` y `explicacion.md`.
  - Commit sugerido: `feat(hud): agrega cinematica inicial con curva de Bezier y HUD de notas/estados`
- [ ] **Etapa F — Audio (`pyglet.media`) + Cierre Final:**
  - Sonidos `.wav` en `assets/audio/`: ambiente nocturno en loop (`pyglet.media.Player`) + SFX (`streaming=False`) al recoger nota, proximidad de peligro y victoria/derrota.
  - Cerrar `README.txt` (controles, diagrama Scene Graph, tabla 7.0 pts, Declaración de Uso de IA completa) y `explicacion.md`.
  - Commit sugerido: `feat(audio): integra musica ambiental y efectos con pyglet.media y cierra README`

---

## 4. Fragmentos Oficiales de Referencia (`CC3501/auxiliares2026-1`)

Embebidos aquí para poder trabajar en cualquier PC sin necesidad de clonar el repositorio completo de `CC3501/`.

### 4.1 Resolución AABB por Mínima Penetración — `auxiliares2026-1/aux10/P5.py` (líneas 96-119)
*(Usar junto a `utils/colliders.py` que ya está dentro de `T3Mine/utils/colliders.py`)*
```python
def resolve_collision(self, colliders_list, chunks):
    for collider in colliders_list:
        if not collider.detect_collision(self.collider):
            continue

        d1 = collider.min - self.collider.max
        d2 = collider.max - self.collider.min
        dist = d1 if np.linalg.norm(d1) < np.linalg.norm(d2) else d2

        # Determinamos cual es el eje de minima penetracion
        min_dist = abs(dist[0])
        axis = 0
        for i in range(3):  # En T3Mine solo necesitamos X (0) y Z (2)
            if abs(dist[i]) < min_dist:
                min_dist = abs(dist[i])
                axis = i

        # Construimos el vector de correccion posicional
        desplz = np.zeros(3)
        desplz[axis] = dist[axis]

        self.player_pos += desplz
        self.collider.set_position(self.player_pos)
```

### 4.2 Curva de Bézier Cúbica 3D — `auxiliares2026-1/aux11/P1.py` (líneas 50-55)
```python
def lerp(t, P0, P1):
    return P0 * (1 - t) + P1 * t

def bezierCurve(t, P0, P1, P2, P3):
    return (
        P0 * pow(1 - t, 3)
        + P1 * 3 * t * pow(1 - t, 2)
        + P2 * 3 * pow(t, 2) * (1 - t)
        + P3 * pow(t, 3)
    )
```

### 4.3 HUD 2D con `pyglet.text.Label` — `auxiliares2026-1/aux10/P4.py` (líneas 191-200 y 280-286)
```python
fps_label = pyglet.text.Label(
    text="FPS: 0.00",
    font_name="Arial",
    font_size=14,
    x=controller.width - 10,
    y=controller.height - 10,
    anchor_x="right",
    anchor_y="top",
    color=(255, 255, 255, 255),
)

@controller.event
def on_draw():
    controller.clear()
    glEnable(GL_DEPTH_TEST)
    world.draw()

    glDisable(GL_DEPTH_TEST)
    fps_label.draw()
```

---

## 5. Comandos Útiles de Prueba (Windows PowerShell)
```powershell
# Ejecutar el juego simulando terminal Windows sin UTF-8 forzado (detecta tildes en GLSL)
$env:PYTHONUTF8 = "0"
uv run python t3.py
```
