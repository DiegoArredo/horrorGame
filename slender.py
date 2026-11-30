import os

import numpy as np
from pyglet.gl import *  # type: ignore

from myUtils import myShapes
from utils.camera import FreeCamera
from utils.drawables import Material, Model, PointLight, Texture
from utils.helpers import init_pipeline


# ============================ INICIALIZACIÓN ============================

def init_controller(controller):
    """Inicializa el pipeline de shaders y el diccionario de texturas pixel art."""
    root = os.path.dirname(__file__)
    tex_dir = os.path.join(root, "assets", "textures")
    controller.pipeline = init_pipeline(
        os.path.join(root, "tarea3.vert"),
        os.path.join(root, "tarea3.frag"),
    )

    def cargar_tex(ruta_rel):
        return Texture(
            os.path.join(tex_dir, ruta_rel),
            minFilterMode=GL_NEAREST,
            maxFilterMode=GL_NEAREST,
        )

    controller.textures = {
        "tileset":  cargar_tex(os.path.join("Top Down Tileset (map)", "tileset.png")),
        "warden":   cargar_tex("player_sheet.png"),
        "summoner": cargar_tex("enemy_sheet.png"),
        "tree1":    cargar_tex(os.path.join("Trees (map)", "Animated Trees", "Blood Tree 1 Sprite Sheet 112x128.png")),
        "tree2":    cargar_tex(os.path.join("Trees (map)", "Animated Trees", "Blood Tree 2 Sprite Sheet 128x96.png")),
        "campfire": cargar_tex(os.path.join("Custom Fires", "Wood Base Fires", "Orange", "Custom Fires-Mild.png")),
        "items":    cargar_tex(os.path.join("Animated Items & collects", "16x16 spritesheet.png")),
        "house":    cargar_tex(os.path.join("Top Down Tileset (map)", "Pre-Built Homes", "Pre-built house 1.png")),
    }


def buscar_pos(rng, ocupados, radio, limite=22.0):
    """Elige una posición libre (x, z) sin chocar con nada ya colocado en `ocupados`."""
    for _ in range(100):
        x = float(rng.uniform(-limite, limite))
        z = float(rng.uniform(-limite, limite))
        if all((x - ox) ** 2 + (z - oz) ** 2 >= (radio + r) ** 2 for ox, oz, r in ocupados):
            ocupados.append((x, z, radio))
            return x, z
    ocupados.append((0.0, limite, radio))
    return 0.0, limite


def init_mapa(world, controller, meshes, seed=None):
    """
    Genera el bosque en el grafo de escena (mismo patrón modular de init_enemies en T2):
      - 3 fogatas (colgadas en el grupo `campfires`, creado antes del suelo)
      - 2 casas abandonadas (Pre-built house 1.png)
      - 8 notas coleccionables
      - 24 árboles (Blood Tree 1 y 2)
    Con seed=None cada partida genera un mapa distinto; pasa un int para repetirlo.
    """
    rng = np.random.default_rng(seed)
    pipe = controller.pipeline
    tex = controller.textures
    tilt = -np.radians(36.0)

    # Zona libre inicial alrededor del jugador en (0, 0) y del enemigo en (8, -8)
    ocupados = [(0.0, 0.0, 4.0), (8.0, -8.0, 2.5)]
    mat = Material(ambient=[1.0, 1.0, 1.0], diffuse=[1.0, 1.0, 1.0], specular=[0.05, 0.05, 0.05], shininess=8.0)

    # --- 1. FOGATAS (3 Zonas Seguras con PointLight cálida + atenuación cuadrática) ---
    controller.campfires = []
    for i in range(3):
        cx, cz = buscar_pos(rng, ocupados, radio=3.8, limite=18.0)
        cf_light = PointLight(
            ambient=[0.03, 0.01, 0.0],
            diffuse=[1.6, 0.75, 0.20],
            specular=[0.0, 0.0, 0.0],
            constant=1.0,
            linear=0.55,
            quadratic=0.65,
        )
        world.add_node(f"campfire_{i}", attach_to="campfires", position=[cx, 0.0, cz])
        world.add_node(
            f"campfire_light_{i}",
            attach_to=f"campfire_{i}",
            position=[0.0, 1.1, 0.0],
            light=cf_light,
            pipeline=pipe,
        )
        world.add_node(
            f"campfire_sprite_{i}",
            attach_to=f"campfire_{i}",
            mesh=meshes["campfire"],
            texture=tex["campfire"],
            material=mat,
            pipeline=pipe,
            rotation=[tilt, 0.0, 0.0],
            scale=[1.4, 1.5, 1.0],
            cull_face=False,
        )
        controller.campfires.append({
            "name": f"campfire_{i}",
            "sprite": f"campfire_sprite_{i}",
            "light": cf_light,
            "position": np.array([cx, 0.0, cz], dtype=np.float32),
            "safe_radius": 4.0,
        })

    # --- 2. CASAS ABANDONADAS (2) ---
    world.add_node("houses")
    controller.houses = []
    for i in range(2):
        hx, hz = buscar_pos(rng, ocupados, radio=4.5, limite=20.0)
        world.add_node(
            f"house_{i}",
            attach_to="houses",
            mesh=meshes["base"],
            texture=tex["house"],
            material=mat,
            pipeline=pipe,
            position=[hx, 0.0, hz],
            rotation=[-np.radians(40.0), 0.0, 0.0],
            scale=[5.6, 2.55, 1.0],
            cull_face=False,
        )
        controller.houses.append({
            "name": f"house_{i}",
            "position": np.array([hx, 0.0, hz], dtype=np.float32),
            "half_size": np.array([2.5, 1.0, 1.0], dtype=np.float32),
        })

    # --- 3. NOTAS COLECCIONABLES (8) ---
    world.add_node("notes")
    controller.notes = []
    for i in range(8):
        nx, nz = buscar_pos(rng, ocupados, radio=2.2, limite=21.0)
        world.add_node(
            f"note_{i}",
            attach_to="notes",
            mesh=meshes["note"],
            texture=tex["items"],
            material=mat,
            pipeline=pipe,
            position=[nx, 0.25, nz],
            rotation=[tilt, 0.0, 0.0],
            scale=[0.75, 0.75, 1.0],
            cull_face=False,
        )
        controller.notes.append({
            "name": f"note_{i}",
            "position": np.array([nx, 0.25, nz], dtype=np.float32),
            "collected": False,
        })

    # --- 4. BOSQUE DE ÁRBOLES (24 Blood Trees) ---
    world.add_node("trees")
    controller.trees = []
    for i in range(24):
        tx, tz = buscar_pos(rng, ocupados, radio=2.2, limite=24.0)
        es_tipo1 = (i % 2 == 0)
        t_tex = tex["tree1"] if es_tipo1 else tex["tree2"]
        bw, bh = (3.5, 4.0) if es_tipo1 else (4.4, 3.3)
        flip = -1.0 if rng.random() < 0.5 else 1.0

        world.add_node(
            f"tree_{i}",
            attach_to="trees",
            mesh=meshes["tree"],
            texture=t_tex,
            material=mat,
            pipeline=pipe,
            position=[tx, 0.0, tz],
            rotation=[tilt, 0.0, 0.0],
            scale=[bw * flip, bh, 1.0],
            cull_face=False,
        )
        controller.trees.append({
            "name": f"tree_{i}",
            "position": np.array([tx, 0.0, tz], dtype=np.float32),
            "trunk_half": 0.45,
        })


# ============================ ACTUALIZACIÓN POR FRAME ============================

def update_player(world, controller):
    """Actualiza posición (X, Z) y dirección del jugador con WASD (estilo update_ship de T2)."""
    dx = float(controller.right) - float(controller.left)
    dz = float(controller.down) - float(controller.up)

    direction = np.array([dx, 0.0, dz], dtype=np.float32)
    norm = np.linalg.norm(direction)
    if norm > 0.0:
        direction /= norm

    pos = world["player"]["position"] + direction * 6.0 * controller.dt
    pos[0] = np.clip(pos[0], -28.0, 28.0)
    pos[2] = np.clip(pos[2], -28.0, 28.0)
    world["player"]["position"] = pos

    if controller.right:
        controller.direction = 1
    elif controller.left:
        controller.direction = -1
    world["player"]["scale"] = np.array([1.0 * controller.direction, 1.4, 1.0], dtype=np.float32)


def update_camera(camera, dt, world):
    """Mantiene la cámara inclinada siguiendo al jugador (como en T2)."""
    player_pos = world["player"]["position"]
    camera.position = player_pos + np.array([0.0, 4.5, 3.8], dtype=np.float32)
    camera.update()


def update_lights(world, controller):
    """
    Actualiza la linterna 360° hacia el cursor del mouse y el parpadeo de las fogatas.
    Como el jugador está centrado en la pantalla, el vector desde el centro de la ventana
    al cursor (dx, -dy) da directamente el ángulo yaw en 360° sobre el plano XZ.
    """
    player_pos = world["player"]["position"]
    dx = controller.mouse_x - controller.width / 2.0
    dz = -(controller.mouse_y - controller.height / 2.0)  # arriba en pantalla = -Z
    yaw = float(np.arctan2(dx, dz))

    # Posición de la linterna y del halo cercano alrededor del jugador
    world["flashlight"]["position"] = player_pos + np.array([0.0, 0.9, 0.0], dtype=np.float32)
    world["flashlight"]["rotation"] = np.array([0.18, yaw, 0.0], dtype=np.float32)
    world["player_light"]["position"] = player_pos + np.array([0.0, 0.9, 0.45], dtype=np.float32)

    # Parpadeo suave (flicker) en la intensidad cálida de las 3 fogatas
    for i, cf in enumerate(controller.campfires):
        pulso = 1.0 + 0.15 * np.sin(controller.time * 7.5 + i * 2.1)
        cf["light"].diffuse = np.array([1.6 * pulso, 0.75 * pulso, 0.20 * pulso], dtype=np.float32)


# ============================ HELPERS DE SPRITES Y CÁMARA ============================

def get_sprite_uv(col, gl_row, cols, rows):
    """Versión general de get_atlas_uv (T2) para cualquier sprite sheet de cols x rows."""
    dx = 1.0 / cols
    dy = 1.0 / rows
    return [
        dx * col,       dy * gl_row,
        dx * (col + 1), dy * gl_row,
        dx * (col + 1), dy * (gl_row + 1),
        dx * col,       dy * (gl_row + 1),
    ]


def crear_animacion(cols, rows, gl_row, num_frames, pipeline):
    """Crea la lista de Model (1 por cuadro) usando myShapes.GroundedSquare, ya subidos a GPU."""
    frames = []
    for col in range(num_frames):
        uv = get_sprite_uv(col, gl_row, cols, rows)
        m = Model(
            myShapes.GroundedSquare["position"],
            uv,
            index_data=myShapes.GroundedSquare["indices"],
            normal_data=myShapes.GroundedSquare["normal"],
        )
        m.init_gpu_data(pipeline)
        frames.append(m)
    return frames


class MyCam(FreeCamera):
    def __init__(self, position=np.array([0, 0, 0]), camera_type="perspective"):
        super().__init__(position, camera_type)
        self.direction = np.array([0, 0, 0])
        self.speed = 2

    def time_update(self, dt):
        self.update()
        dir = self.direction[0] * self.forward + self.direction[1] * self.right
        dir_norm = np.linalg.norm(dir)
        if dir_norm:
            dir /= dir_norm
        self.position += dir * self.speed * dt
        self.focus = self.position + self.forward
