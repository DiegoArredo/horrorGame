import os

import numpy as np
import pyglet
from pyglet.gl import *  # type: ignore

from utils import colliders
from utils.camera import FreeCamera
from utils.drawables import Material, Model, PointLight, Texture
from utils.helpers import init_pipeline


# ============================ PRIMITIVA DE SPRITES ============================

# Igual a utils.shapes.Square, pero subido 0.5 en Y para que los pies queden en y = 0.
# Así al escalar o inclinar cualquier sprite, su base sigue apoyada en el suelo.
GroundedSquare = {
    'position': [
        -0.5, 0.0, 0.0,
         0.5, 0.0, 0.0,
         0.5, 1.0, 0.0,
        -0.5, 1.0, 0.0],
    'uv': [
        0, 0,
        1, 0,
        1, 1,
        0, 1],
    'normal': [0, 0, 1] * 4,
    'indices': [
        0, 1, 2,
        2, 3, 0]
}


def distancia_xz(pos1, pos2):
    """Calcula la distancia euclidiana en el plano horizontal (X, Z)."""
    dx = pos1[0] - pos2[0]
    dz = pos1[2] - pos2[2]
    return np.sqrt(dx * dx + dz * dz)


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


def buscar_pos(ocupados, radio, limite=22.0):
    """Elige una posición libre (x, z) sin chocar con nada ya colocado en `ocupados`."""
    for _ in range(100):
        x = np.random.uniform(-limite, limite)
        z = np.random.uniform(-limite, limite)

        libre = True
        for ox, oz, r in ocupados:
            dx = x - ox
            dz = z - oz
            dist = np.sqrt(dx * dx + dz * dz)
            if dist < (radio + r):
                libre = False
                break

        if libre:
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
    if seed is not None:
        np.random.seed(seed)

    pipe = controller.pipeline
    tex = controller.textures
    tilt = -np.radians(36.0)

    # Zona libre inicial alrededor del jugador en (0, 0) y del enemigo en (8, -8)
    ocupados = [(0.0, 0.0, 4.0), (8.0, -8.0, 2.5)]
    mat = Material(ambient=[1.0, 1.0, 1.0], diffuse=[1.0, 1.0, 1.0], specular=[0.05, 0.05, 0.05], shininess=8.0)

    # --- 1. FOGATAS (3 Zonas Seguras con PointLight cálida + atenuación cuadrática) ---
    controller.campfires = []
    for i in range(3):
        cx, cz = buscar_pos(ocupados, radio=3.8, limite=18.0)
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
            "position": np.array([cx, 0.0, cz]),
            "safe_radius": 4.0,
        })

    # --- 2. CASAS ABANDONADAS (2) ---
    world.add_node("houses")
    controller.houses = []
    for i in range(2):
        hx, hz = buscar_pos(ocupados, radio=4.5, limite=20.0)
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
            "position": np.array([hx, 0.0, hz]),
            "half_size": np.array([2.5, 1.0, 1.0]),
        })

    # --- 3. NOTAS COLECCIONABLES (8) ---
    world.add_node("notes")
    controller.notes = []
    for i in range(8):
        nx, nz = buscar_pos(ocupados, radio=2.2, limite=21.0)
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
            "position": np.array([nx, 0.25, nz]),
            "collected": False,
        })

    # --- 4. BOSQUE DE ÁRBOLES (24 Blood Trees) ---
    world.add_node("trees")
    controller.trees = []
    for i in range(24):
        tx, tz = buscar_pos(ocupados, radio=2.2, limite=24.0)
        if i % 2 == 0:
            t_tex = tex["tree1"]
            bw = 3.5
            bh = 4.0
        else:
            t_tex = tex["tree2"]
            bw = 4.4
            bh = 3.3

        if np.random.random() < 0.5:
            flip = -1.0
        else:
            flip = 1.0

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
            "position": np.array([tx, 0.0, tz]),
            "trunk_half": 0.45,
        })


def init_colliders(controller):
    """
    Registra las cajas AABB del jugador, los 24 troncos de árboles y las 2 casas
    en un CollisionManager del curso (utils/colliders.py, como en aux10/P4 y P5).
    """
    manager = colliders.CollisionManager()

    # AABB del jugador alineada a los pies (y = 0..1.4)
    player_box = colliders.AABB("player", [-0.35, 0.0, -0.35], [0.35, 1.4, 0.35])
    player_box.set_position([0.0, 0.0, 0.0])
    manager.add_collider(player_box)

    # AABB de los troncos de árboles (±trunk_half en XZ)
    for tree in controller.trees:
        h = tree["trunk_half"]
        box = colliders.AABB(tree["name"], [-h, 0.0, -h], [h, 2.0, h])
        box.set_position(tree["position"])
        manager.add_collider(box)

    # AABB de las casas (en Z va de -hz a +0.25 porque el billboard se inclina -40° hacia -Z)
    for house in controller.houses:
        hx = house["half_size"][0]
        hy = house["half_size"][1]
        hz = house["half_size"][2]
        box = colliders.AABB(house["name"], [-hx, 0.0, -hz], [hx, hy * 2.0, 0.25])
        box.set_position(house["position"])
        manager.add_collider(box)

    controller.collision_manager = manager


# ============================ ACTUALIZACIÓN POR FRAME ============================

def update_player(world, controller):
    """Actualiza posición (X, Z) y dirección del jugador con WASD (estilo update_ship de T2)."""
    dx = 0.0
    dz = 0.0

    if controller.right:
        dx += 1.0
    if controller.left:
        dx -= 1.0
    if controller.down:
        dz += 1.0
    if controller.up:
        dz -= 1.0

    direction = np.array([dx, 0.0, dz])
    norm = np.linalg.norm(direction)
    if norm > 0:
        direction = direction / norm

    velocidad = 6.0
    pos = world["player"]["position"] + direction * velocidad * controller.dt
    pos[0] = np.clip(pos[0], -28.0, 28.0)
    pos[2] = np.clip(pos[2], -28.0, 28.0)
    world["player"]["position"] = pos

    if controller.right:
        controller.direction = 1
    elif controller.left:
        controller.direction = -1
    world["player"]["scale"] = np.array([1.0 * controller.direction, 1.4, 1.0])


def resolve_collisions(world, controller):
    """
    Detección y respuesta discreta AABB por eje de mínima penetración en XZ
    (basado en aux10/P5.py usando utils/colliders.py).
    """
    manager = controller.collision_manager
    if manager is None:
        return

    player_pos = world["player"]["position"]
    manager.set_position("player", player_pos)
    colisiones = manager.check_collision("player")
    if not colisiones:
        return

    player_col = manager["player"]
    for nombre in colisiones:
        obs = manager[nombre]
        if obs is None or not obs.detect_collision(player_col):
            continue

        # Penetración hacia ambos lados en cada eje (igual que en aux10/P5.py)
        d1 = obs.min - player_col.max
        d2 = obs.max - player_col.min

        # Elegimos el empuje más corto en X y el empuje más corto en Z
        if abs(d1[0]) < abs(d2[0]):
            pen_x = d1[0]
        else:
            pen_x = d2[0]

        if abs(d1[2]) < abs(d2[2]):
            pen_z = d1[2]
        else:
            pen_z = d2[2]

        # Corregimos solo el eje con menor penetración
        desplz = np.zeros(3)
        if abs(pen_x) < abs(pen_z):
            desplz[0] = pen_x
        else:
            desplz[2] = pen_z

        player_pos = player_pos + desplz
        player_pos[0] = np.clip(player_pos[0], -28.0, 28.0)
        player_pos[2] = np.clip(player_pos[2], -28.0, 28.0)
        world["player"]["position"] = player_pos
        player_col.set_position(player_pos)


def update_notes(world, controller):
    """
    Anima la levitación de las 8 notas y chequea recolección por distancia euclidiana.
    Al recoger una nota se oculta con scale = [0, 0, 0] (igual que enemigos en T2).
    """
    player_pos = world["player"]["position"]

    for i in range(len(controller.notes)):
        note = controller.notes[i]
        if note["collected"]:
            continue

        # Levitación suave en Y para destacar la nota bajo la luz
        nx = note["position"][0]
        nz = note["position"][2]
        nuevo_y = 0.25 + 0.12 * np.sin(controller.time * 3.0 + i)
        world[note["name"]]["position"] = np.array([nx, nuevo_y, nz])

        # Chequeo por distancia euclidiana en el plano XZ
        if distancia_xz(player_pos, note["position"]) < 1.2:
            note["collected"] = True
            world[note["name"]]["scale"] = np.array([0.0, 0.0, 0.0])
            controller.notes_collected += 1
            print(f"Nota recogida! ({controller.notes_collected}/{len(controller.notes)})")

            if controller.notes_collected >= len(controller.notes):
                controller.game_state = "VICTORIA"
                print("VICTORIA! Recogiste las 8 notas. Presiona R para jugar de nuevo.")


def update_enemy(world, controller, enemy_idle, enemy_walk):
    """
    Máquina de estados finitos del Summoner (Slenderman):
      - ACECHANDO    : espera fuera del radio de detección o fuera de la zona segura.
      - PERSIGUIENDO : avanza hacia el jugador con velocidad creciente según notas recogidas.
      - HUYENDO      : retrocede alejándose del fuego si el jugador entra en una zona segura
                       o si el propio enemigo se acerca demasiado a una fogata.
      - GAME_OVER    : captura al jugador cuando la distancia euclidiana < 0.9.
    """
    player_pos = world["player"]["position"]
    enemy_pos = world["enemy"]["position"]
    ex = enemy_pos[0]
    ez = enemy_pos[2]

    # 1. Revisar si el jugador está dentro del radio seguro de alguna fogata
    fogata_jugador = None
    for cf in controller.campfires:
        if distancia_xz(player_pos, cf["position"]) <= cf["safe_radius"]:
            fogata_jugador = cf
            break

    estaba_seguro = controller.in_safe_zone
    controller.in_safe_zone = (fogata_jugador is not None)
    if controller.in_safe_zone and not estaba_seguro:
        print("Entraste a ZONA SEGURA (fogata).")
    elif not controller.in_safe_zone and estaba_seguro:
        print("Saliste de la zona segura.")

    # 2. Revisar si el enemigo se acercó demasiado a alguna fogata
    fogata_enemigo = None
    for cf in controller.campfires:
        if distancia_xz(enemy_pos, cf["position"]) < cf["safe_radius"] + 0.5:
            fogata_enemigo = cf
            break

    # 3. Parámetros de dificultad progresiva según notas recogidas (0..8)
    speed = 2.6 + 0.30 * controller.notes_collected
    detect_radius = 14.0 + 2.5 * controller.notes_collected
    dist_player = distancia_xz(player_pos, enemy_pos)

    move_x = 0.0
    move_z = 0.0

    # 4. Transiciones de estado
    if fogata_enemigo is not None:
        # El enemigo pisó cerca del fuego: huye alejándose de esa fogata
        controller.enemy_state = "HUYENDO"
        dx = ex - fogata_enemigo["position"][0]
        dz = ez - fogata_enemigo["position"][2]
        dist = np.sqrt(dx * dx + dz * dz)
        if dist > 0:
            move_x = (dx / dist) * (speed * 1.15)
            move_z = (dz / dist) * (speed * 1.15)
        else:
            move_x = speed

    elif fogata_jugador is not None:
        # El jugador está protegido por la fogata: si el enemigo está cerca (< 9.0) huye, si no acecha
        dx = ex - fogata_jugador["position"][0]
        dz = ez - fogata_jugador["position"][2]
        dist_cf = np.sqrt(dx * dx + dz * dz)
        if dist_cf < 9.0:
            controller.enemy_state = "HUYENDO"
            if dist_cf > 0:
                move_x = (dx / dist_cf) * (speed * 1.15)
                move_z = (dz / dist_cf) * (speed * 1.15)
            else:
                move_x = speed
        else:
            controller.enemy_state = "ACECHANDO"

    elif dist_player < 0.9:
        # Captura del jugador -> GAME OVER
        controller.game_state = "GAME_OVER"
        world["enemy"]["mesh"] = enemy_idle[int(controller.time * 8) % len(enemy_idle)]
        print("GAME OVER! Te atrapo el Summoner. Presiona R para reiniciar.")
        return

    elif dist_player <= detect_radius:
        # Persigue al jugador
        controller.enemy_state = "PERSIGUIENDO"
        dx = player_pos[0] - ex
        dz = player_pos[2] - ez
        dist = np.sqrt(dx * dx + dz * dz)
        if dist > 0:
            move_x = (dx / dist) * speed
            move_z = (dz / dist) * speed

    else:
        controller.enemy_state = "ACECHANDO"

    # 5. Aplicar desplazamiento, volteo horizontal y animación correspondiente
    if move_x != 0.0 or move_z != 0.0:
        nuevo_x = np.clip(ex + move_x * controller.dt, -27.0, 27.0)
        nuevo_z = np.clip(ez + move_z * controller.dt, -27.0, 27.0)
        world["enemy"]["position"] = np.array([nuevo_x, 0.0, nuevo_z])

        if move_x > 0:
            controller.enemy_direction = 1
        elif move_x < 0:
            controller.enemy_direction = -1
        world["enemy"]["scale"] = np.array([1.1 * controller.enemy_direction, 2.0, 1.0])
        world["enemy"]["mesh"] = enemy_walk[int(controller.time * 9) % len(enemy_walk)]
    else:
        world["enemy"]["mesh"] = enemy_idle[int(controller.time * 8) % len(enemy_idle)]


def reset_game(world, controller):
    """Reinicia posición del jugador, Summoner, las 8 notas y estado de partida (tecla R)."""
    world["player"]["position"] = np.array([0.0, 0.0, 0.0])
    controller.direction = 1
    world["player"]["scale"] = np.array([1.0, 1.4, 1.0])
    if controller.collision_manager is not None:
        controller.collision_manager.set_position("player", world["player"]["position"])

    world["enemy"]["position"] = np.array([8.0, 0.0, -8.0])
    controller.enemy_direction = 1
    world["enemy"]["scale"] = np.array([1.1, 2.0, 1.0])
    controller.enemy_state = "ACECHANDO"
    controller.in_safe_zone = False

    for note in controller.notes:
        note["collected"] = False
        nx = note["position"][0]
        nz = note["position"][2]
        world[note["name"]]["position"] = np.array([nx, 0.25, nz])
        world[note["name"]]["scale"] = np.array([0.75, 0.75, 1.0])

    controller.notes_collected = 0
    controller.cinematic_t = 1.0
    controller.game_state = "JUGANDO"
    controller.paused = False
    controller.left = False
    controller.right = False
    controller.up = False
    controller.down = False
    print("Partida reiniciada!")


def update_camera(camera, dt, world):
    """Mantiene la cámara inclinada siguiendo al jugador (como en T2)."""
    player_pos = world["player"]["position"]
    camera.position = player_pos + np.array([0.0, 4.5, 3.8])
    camera.update()


def bezierCurve(t, P0, P1, P2, P3):
    """Curva de Bézier cúbica 3D (copiada de aux11/P1.py)."""
    return (
        P0 * pow(1 - t, 3)
        + P1 * 3 * t * pow(1 - t, 2)
        + P2 * 3 * pow(t, 2) * (1 - t)
        + P3 * pow(t, 3)
    )


def update_cinematic(camera, controller):
    """
    Cinemática inicial in-engine (~6s, saltable con SPACE):
    recorre una curva de Bézier cúbica 3D sobre el bosque y aterriza
    exactamente en la posición de cámara de juego [0.0, 4.5, 3.8].
    """
    controller.cinematic_t += controller.dt / 6.0
    if controller.cinematic_t >= 1.0:
        controller.cinematic_t = 1.0
        controller.game_state = "JUGANDO"

    P0 = np.array([-10.0, 11.5, 13.5])
    P1 = np.array([12.0, 9.5, 4.0])
    P2 = np.array([5.0, 6.0, 10.5])
    P3 = np.array([0.0, 4.5, 3.8])

    camera.position = bezierCurve(controller.cinematic_t, P0, P1, P2, P3)
    camera.update()


def init_hud(controller):
    """Crea las etiquetas 2D del HUD usando pyglet.text.Label (como en aux10/P4.py)."""
    w = controller.width
    h = controller.height
    controller.hud = {
        "notes": pyglet.text.Label(
            text="NOTAS: 0 / 8",
            font_name="Arial",
            font_size=20,
            x=20,
            y=h - 20,
            anchor_x="left",
            anchor_y="top",
            color=(255, 255, 255, 255),
        ),
        "safe": pyglet.text.Label(
            text="ZONA SEGURA",
            font_name="Arial",
            font_size=18,
            x=w // 2,
            y=h - 20,
            anchor_x="center",
            anchor_y="top",
            color=(255, 200, 100, 255),
        ),
        "controls": pyglet.text.Label(
            text="WASD: Mover | Mouse: Linterna | F: Luz | P: Pausa | R: Reiniciar",
            font_name="Arial",
            font_size=12,
            x=20,
            y=18,
            anchor_x="left",
            anchor_y="bottom",
            color=(190, 190, 190, 210),
        ),
        "lore": pyglet.text.Label(
            text="",
            font_name="Arial",
            font_size=20,
            x=w // 2,
            y=75,
            anchor_x="center",
            anchor_y="bottom",
            color=(235, 235, 235, 255),
        ),
        "skip": pyglet.text.Label(
            text="Presiona SPACE para saltar",
            font_name="Arial",
            font_size=13,
            x=w // 2,
            y=35,
            anchor_x="center",
            anchor_y="bottom",
            color=(180, 180, 180, 220),
        ),
        "center_title": pyglet.text.Label(
            text="",
            font_name="Arial",
            font_size=42,
            x=w // 2,
            y=h // 2 + 30,
            anchor_x="center",
            anchor_y="center",
            color=(255, 255, 255, 255),
        ),
        "center_sub": pyglet.text.Label(
            text="",
            font_name="Arial",
            font_size=18,
            x=w // 2,
            y=h // 2 - 25,
            anchor_x="center",
            anchor_y="center",
            color=(220, 220, 220, 255),
        ),
    }


def draw_hud(controller):
    """Dibuja el HUD 2D sobre la escena 3D con glDisable(GL_DEPTH_TEST) (aux10/P4.py)."""
    hud = controller.hud
    if not hud:
        return

    glDisable(GL_DEPTH_TEST)

    if controller.game_state == "CINEMATICA":
        if controller.cinematic_t < 0.35:
            hud["lore"].text = "El bosque se oscurece... algo te observa entre los arboles."
        elif controller.cinematic_t < 0.70:
            hud["lore"].text = "Encuentra las 8 notas perdidas con tu linterna."
        else:
            hud["lore"].text = "Las fogatas son tu unico refugio. No dejes que te alcance."
        hud["lore"].draw()
        hud["skip"].draw()
        return

    # HUD principal durante partida y pantallas finales
    hud["notes"].text = f"NOTAS: {controller.notes_collected} / {len(controller.notes)}"
    hud["notes"].draw()

    if controller.game_state == "JUGANDO":
        hud["controls"].draw()
        if controller.in_safe_zone:
            hud["safe"].draw()
        if controller.paused:
            hud["center_title"].text = "PAUSA"
            hud["center_title"].color = (255, 255, 255, 255)
            hud["center_sub"].text = "Presiona P para continuar"
            hud["center_title"].draw()
            hud["center_sub"].draw()
    elif controller.game_state == "VICTORIA":
        hud["center_title"].text = "VICTORIA"
        hud["center_title"].color = (140, 255, 160, 255)
        hud["center_sub"].text = "Recogiste las 8 notas - Presiona R para jugar de nuevo"
        hud["center_title"].draw()
        hud["center_sub"].draw()
    elif controller.game_state == "GAME_OVER":
        hud["center_title"].text = "GAME OVER"
        hud["center_title"].color = (255, 80, 80, 255)
        hud["center_sub"].text = "El Summoner te atrapo - Presiona R para reintentar"
        hud["center_title"].draw()
        hud["center_sub"].draw()


def update_lights(world, controller):
    """
    Actualiza la linterna 360° hacia el cursor del mouse y el parpadeo de las fogatas.
    Como el jugador está centrado en la pantalla, el vector desde el centro de la ventana
    al cursor (dx, -dy) da directamente el ángulo yaw en 360° sobre el plano XZ.
    """
    player_pos = world["player"]["position"]
    dx = controller.mouse_x - controller.width / 2.0
    dz = -(controller.mouse_y - controller.height / 2.0)  # arriba en pantalla = -Z
    yaw = np.arctan2(dx, dz)

    # Posición de la linterna y del halo cercano alrededor del jugador
    world["flashlight"]["position"] = player_pos + np.array([0.0, 0.9, 0.0])
    world["flashlight"]["rotation"] = np.array([0.18, yaw, 0.0])
    world["player_light"]["position"] = player_pos + np.array([0.0, 0.9, 0.45])

    # Parpadeo suave (flicker) en la intensidad cálida de las 3 fogatas
    for i in range(len(controller.campfires)):
        cf = controller.campfires[i]
        pulso = 1.0 + 0.15 * np.sin(controller.time * 7.5 + i * 2.1)
        cf["light"].diffuse = np.array([1.6 * pulso, 0.75 * pulso, 0.20 * pulso])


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
    """Crea la lista de Model (1 por cuadro) usando GroundedSquare, ya subidos a GPU."""
    frames = []
    for col in range(num_frames):
        uv = get_sprite_uv(col, gl_row, cols, rows)
        m = Model(
            GroundedSquare["position"],
            uv,
            index_data=GroundedSquare["indices"],
            normal_data=GroundedSquare["normal"],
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
