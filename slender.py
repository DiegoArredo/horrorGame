import os

import numpy as np
import pyglet
from pyglet.gl import *  # type: ignore

from utils import colliders
from utils.camera import FreeCamera
from utils.drawables import Material, Model, PointLight, Texture
from utils.helpers import init_pipeline


# Cuadrado vertical igual a shapes.Square pero con la base en y = 0 (en vez de -0.5)
# Asi los sprites quedan apoyados en el suelo al escalarlos o inclinarlos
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


# Calcula la distancia euclidiana entre dos posiciones en el plano horizontal XZ
def distancia_xz(pos1, pos2):
    dx = pos1[0] - pos2[0]
    dz = pos1[2] - pos2[2]
    return np.sqrt(dx * dx + dz * dz)


# Inicializa el pipeline de shaders y carga todas las texturas del juego
def init_controller(controller):
    root = os.path.dirname(__file__)
    tex_dir = root + "/assets/textures/"

    controller.pipeline = init_pipeline(root + "/tarea3.vert", root + "/tarea3.frag")

    controller.textures["tileset"] = Texture(
        tex_dir + "Top Down Tileset (map)/tileset.png",
        minFilterMode=GL_NEAREST,
        maxFilterMode=GL_NEAREST,
    )
    controller.textures["warden"] = Texture(
        tex_dir + "player_sheet.png",
        minFilterMode=GL_NEAREST,
        maxFilterMode=GL_NEAREST,
    )
    controller.textures["summoner"] = Texture(
        tex_dir + "enemy_sheet.png",
        minFilterMode=GL_NEAREST,
        maxFilterMode=GL_NEAREST,
    )
    controller.textures["tree1"] = Texture(
        tex_dir + "Trees (map)/Animated Trees/Blood Tree 1 Sprite Sheet 112x128.png",
        minFilterMode=GL_NEAREST,
        maxFilterMode=GL_NEAREST,
    )
    controller.textures["tree2"] = Texture(
        tex_dir + "Trees (map)/Animated Trees/Blood Tree 2 Sprite Sheet 128x96.png",
        minFilterMode=GL_NEAREST,
        maxFilterMode=GL_NEAREST,
    )
    controller.textures["campfire"] = Texture(
        tex_dir + "Custom Fires/Wood Base Fires/Orange/Custom Fires-Mild.png",
        minFilterMode=GL_NEAREST,
        maxFilterMode=GL_NEAREST,
    )
    controller.textures["items"] = Texture(
        tex_dir + "Animated Items & collects/16x16 spritesheet.png",
        minFilterMode=GL_NEAREST,
        maxFilterMode=GL_NEAREST,
    )
    controller.textures["house"] = Texture(
        tex_dir + "Top Down Tileset (map)/Pre-Built Homes/Pre-built house 1.png",
        minFilterMode=GL_NEAREST,
        maxFilterMode=GL_NEAREST,
    )


# Busca una posicion aleatoria (x, z) que no choque con los objetos ya colocados
def buscar_pos(ocupados, radio, limite=22.0):
    for intento in range(100):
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


# Crea el mapa en el grafo de escena: 3 fogatas, 2 casas, 8 notas y 24 arboles
def init_mapa(world, controller, campfire_frames):
    pipe = controller.pipeline
    tex = controller.textures
    tilt = -np.radians(36.0)

    # Meshes estaticos del mapa
    base_mesh = Model(
        GroundedSquare["position"],
        GroundedSquare["uv"],
        index_data=GroundedSquare["indices"],
        normal_data=GroundedSquare["normal"],
    )
    tree_mesh = Model(
        GroundedSquare["position"],
        get_sprite_uv(col=0, gl_row=3, cols=16, rows=4),
        index_data=GroundedSquare["indices"],
        normal_data=GroundedSquare["normal"],
    )
    note_mesh = Model(
        GroundedSquare["position"],
        get_sprite_uv(col=0, gl_row=15, cols=14, rows=25),
        index_data=GroundedSquare["indices"],
        normal_data=GroundedSquare["normal"],
    )

    # Guardamos espacio libre alrededor del jugador (0, 0) y del enemigo (8, -8)
    ocupados = [(0.0, 0.0, 4.0), (8.0, -8.0, 2.5)]
    mat = Material(
        ambient=[1.0, 1.0, 1.0],
        diffuse=[1.0, 1.0, 1.0],
        specular=[0.05, 0.05, 0.05],
        shininess=8.0,
    )

    # 1. Fogatas (3 zonas seguras, cada una con su luz puntual y su sprite)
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
            mesh=campfire_frames[0],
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

    # 2. Casas abandonadas (2)
    world.add_node("houses")
    controller.houses = []
    for i in range(2):
        hx, hz = buscar_pos(ocupados, radio=4.5, limite=20.0)

        world.add_node(
            f"house_{i}",
            attach_to="houses",
            mesh=base_mesh,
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

    # 3. Notas coleccionables (8)
    world.add_node("notes")
    controller.notes = []
    for i in range(8):
        nx, nz = buscar_pos(ocupados, radio=2.2, limite=21.0)

        world.add_node(
            f"note_{i}",
            attach_to="notes",
            mesh=note_mesh,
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

    # 4. Arboles del bosque (24)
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
            mesh=tree_mesh,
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


# Crea las cajas de colision (AABB) para el jugador, los arboles y las casas
def init_colliders(controller):
    manager = colliders.CollisionManager()

    # Caja del jugador
    player_box = colliders.AABB("player", [-0.35, 0.0, -0.35], [0.35, 1.4, 0.35])
    player_box.set_position([0.0, 0.0, 0.0])
    manager.add_collider(player_box)

    # Cajas de los troncos de arboles
    for tree in controller.trees:
        h = tree["trunk_half"]
        box = colliders.AABB(tree["name"], [-h, 0.0, -h], [h, 2.0, h])
        box.set_position(tree["position"])
        manager.add_collider(box)

    # Cajas de las casas
    for house in controller.houses:
        hx = house["half_size"][0]
        hy = house["half_size"][1]
        hz = house["half_size"][2]
        box = colliders.AABB(house["name"], [-hx, 0.0, -hz], [hx, hy * 2.0, 0.25])
        box.set_position(house["position"])
        manager.add_collider(box)

    controller.collision_manager = manager


# Mueve al jugador en el plano XZ segun las teclas WASD/Flechas
def update_player(world, controller):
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


# Revisa colisiones AABB del jugador contra arboles y casas y lo empuja hacia afuera
def resolve_collisions(world, controller):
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
        if obs is None:
            continue
        if not obs.detect_collision(player_col):
            continue

        # Distancias de salida por cada lado
        d1 = obs.min - player_col.max
        d2 = obs.max - player_col.min

        # Elegimos el empuje mas corto en X y en Z
        if abs(d1[0]) < abs(d2[0]):
            pen_x = d1[0]
        else:
            pen_x = d2[0]

        if abs(d1[2]) < abs(d2[2]):
            pen_z = d1[2]
        else:
            pen_z = d2[2]

        # Empujamos solo en el eje de menor penetracion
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


# Hace flotar las notas y revisa si el jugador esta cerca para recogerlas
def update_notes(world, controller):
    player_pos = world["player"]["position"]

    for i in range(len(controller.notes)):
        note = controller.notes[i]
        if note["collected"]:
            continue

        # Movimiento arriba y abajo con seno
        nx = note["position"][0]
        nz = note["position"][2]
        nuevo_y = 0.25 + 0.12 * np.sin(controller.time * 3.0 + i)
        world[note["name"]]["position"] = np.array([nx, nuevo_y, nz])

        # Si el jugador esta a menos de 1.2 unidades, recoge la nota
        if distancia_xz(player_pos, note["position"]) < 1.2:
            note["collected"] = True
            world[note["name"]]["scale"] = np.array([0.0, 0.0, 0.0])
            controller.notes_collected += 1
            print(f"Nota recogida! ({controller.notes_collected}/{len(controller.notes)})")

            if controller.notes_collected >= len(controller.notes):
                controller.game_state = "VICTORIA"
                print("VICTORIA! Recogiste las 8 notas. Presiona R para jugar de nuevo.")


# Actualiza el comportamiento del enemigo (acecha, persigue, huye de fogatas o atrapa al jugador)
def update_enemy(world, controller, enemy_idle, enemy_walk):
    player_pos = world["player"]["position"]
    enemy_pos = world["enemy"]["position"]
    ex = enemy_pos[0]
    ez = enemy_pos[2]

    # 1. Revisar si el jugador esta en una zona segura (cerca de una fogata)
    fogata_jugador = None
    for cf in controller.campfires:
        if distancia_xz(player_pos, cf["position"]) <= cf["safe_radius"]:
            fogata_jugador = cf
            break

    controller.in_safe_zone = (fogata_jugador is not None)

    # 2. Revisar si el enemigo se acerco demasiado a alguna fogata
    fogata_enemigo = None
    for cf in controller.campfires:
        if distancia_xz(enemy_pos, cf["position"]) < cf["safe_radius"] + 0.5:
            fogata_enemigo = cf
            break

    # 3. Velocidad y distancia de deteccion aumentan con cada nota recogida
    speed = 2.6 + 0.30 * controller.notes_collected
    detect_radius = 14.0 + 2.5 * controller.notes_collected
    dist_player = distancia_xz(player_pos, enemy_pos)

    move_x = 0.0
    move_z = 0.0

    # 4. Elegir que hace el enemigo en este frame
    if fogata_enemigo is not None:
        # El enemigo esta muy cerca de una fogata, asi que se aleja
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
        # El jugador esta protegido por la fogata: si el enemigo esta cerca huye, si no espera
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
        # El enemigo atrapo al jugador
        controller.game_state = "GAME_OVER"
        frame_idle = int(controller.time * 8) % len(enemy_idle)
        world["enemy"]["mesh"] = enemy_idle[frame_idle]
        print("GAME OVER! Te atrapo el Summoner. Presiona R para reiniciar.")
        return

    elif dist_player <= detect_radius:
        # El enemigo persigue al jugador
        controller.enemy_state = "PERSIGUIENDO"
        dx = player_pos[0] - ex
        dz = player_pos[2] - ez
        dist = np.sqrt(dx * dx + dz * dz)
        if dist > 0:
            move_x = (dx / dist) * speed
            move_z = (dz / dist) * speed

    else:
        controller.enemy_state = "ACECHANDO"

    # 5. Mover al enemigo y actualizar su sprite
    if move_x != 0.0 or move_z != 0.0:
        nuevo_x = np.clip(ex + move_x * controller.dt, -27.0, 27.0)
        nuevo_z = np.clip(ez + move_z * controller.dt, -27.0, 27.0)
        world["enemy"]["position"] = np.array([nuevo_x, 0.0, nuevo_z])

        if move_x > 0:
            controller.enemy_direction = 1
        elif move_x < 0:
            controller.enemy_direction = -1

        world["enemy"]["scale"] = np.array([1.1 * controller.enemy_direction, 2.0, 1.0])
        frame_walk = int(controller.time * 9) % len(enemy_walk)
        world["enemy"]["mesh"] = enemy_walk[frame_walk]
    else:
        frame_idle = int(controller.time * 8) % len(enemy_idle)
        world["enemy"]["mesh"] = enemy_idle[frame_idle]


# Reinicia jugador, enemigo, notas y estado de la partida (tecla R)
def reset_game(world, controller):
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


# Mantiene la camara siguiendo al jugador desde arriba y atras
def update_camera(camera, dt, world):
    player_pos = world["player"]["position"]
    camera.position = player_pos + np.array([0.0, 4.5, 3.8])
    camera.update()


# Curva de Bezier cubica 3D
def bezierCurve(t, P0, P1, P2, P3):
    return (
        P0 * pow(1 - t, 3)
        + P1 * 3 * t * pow(1 - t, 2)
        + P2 * 3 * pow(t, 2) * (1 - t)
        + P3 * pow(t, 3)
    )


# Mueve la camara por una curva de Bezier al inicio del juego hasta llegar al jugador
def update_cinematic(camera, controller):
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


# Crea las etiquetas de texto 2D para el HUD
def init_hud(controller):
    w = controller.width
    h = controller.height

    controller.hud["notes"] = pyglet.text.Label(
        text="NOTAS: 0 / 8",
        font_name="Arial",
        font_size=20,
        x=20,
        y=h - 20,
        anchor_x="left",
        anchor_y="top",
        color=(255, 255, 255, 255),
    )
    controller.hud["safe"] = pyglet.text.Label(
        text="ZONA SEGURA",
        font_name="Arial",
        font_size=18,
        x=w // 2,
        y=h - 20,
        anchor_x="center",
        anchor_y="top",
        color=(255, 200, 100, 255),
    )
    controller.hud["controls"] = pyglet.text.Label(
        text="WASD: Mover | Mouse: Linterna | F: Luz | P: Pausa | R: Reiniciar",
        font_name="Arial",
        font_size=12,
        x=20,
        y=18,
        anchor_x="left",
        anchor_y="bottom",
        color=(190, 190, 190, 210),
    )
    controller.hud["lore"] = pyglet.text.Label(
        text="",
        font_name="Arial",
        font_size=20,
        x=w // 2,
        y=75,
        anchor_x="center",
        anchor_y="bottom",
        color=(235, 235, 235, 255),
    )
    controller.hud["skip"] = pyglet.text.Label(
        text="Presiona SPACE para saltar",
        font_name="Arial",
        font_size=13,
        x=w // 2,
        y=35,
        anchor_x="center",
        anchor_y="bottom",
        color=(180, 180, 180, 220),
    )
    controller.hud["center_title"] = pyglet.text.Label(
        text="",
        font_name="Arial",
        font_size=42,
        x=w // 2,
        y=h // 2 + 30,
        anchor_x="center",
        anchor_y="center",
        color=(255, 255, 255, 255),
    )
    controller.hud["center_sub"] = pyglet.text.Label(
        text="",
        font_name="Arial",
        font_size=18,
        x=w // 2,
        y=h // 2 - 25,
        anchor_x="center",
        anchor_y="center",
        color=(220, 220, 220, 255),
    )


# Dibuja los textos del HUD encima de la escena 3D
def draw_hud(controller):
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


# Actualiza posicion/rotacion de la linterna con el mouse y el parpadeo de las fogatas
def update_lights(world, controller):
    player_pos = world["player"]["position"]

    # Vector desde el centro de la ventana hacia el cursor del mouse
    dx = controller.mouse_x - controller.width / 2.0
    dz = -(controller.mouse_y - controller.height / 2.0)
    yaw = np.arctan2(dx, dz)

    world["flashlight"]["position"] = player_pos + np.array([0.0, 0.9, 0.0])
    world["flashlight"]["rotation"] = np.array([0.18, yaw, 0.0])
    world["player_light"]["position"] = player_pos + np.array([0.0, 0.9, 0.45])

    # Parpadeo suave en la luz de las fogatas
    for i in range(len(controller.campfires)):
        cf = controller.campfires[i]
        pulso = 1.0 + 0.15 * np.sin(controller.time * 7.5 + i * 2.1)
        cf["light"].diffuse = np.array([1.6 * pulso, 0.75 * pulso, 0.20 * pulso])


# Calcula las coordenadas UV de una celda dentro de un sprite sheet de cols x rows
def get_sprite_uv(col, gl_row, cols, rows):
    dx = 1.0 / cols
    dy = 1.0 / rows
    return [
        dx * col,       dy * gl_row,
        dx * (col + 1), dy * gl_row,
        dx * (col + 1), dy * (gl_row + 1),
        dx * col,       dy * (gl_row + 1),
    ]


# Crea una lista de Model (un cuadro por frame) y los sube a la GPU
def crear_animacion(cols, rows, gl_row, num_frames, pipeline):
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


# Camara heredada de FreeCamera (misma base que Tarea 2)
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
