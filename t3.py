import os
import sys

import numpy as np
from pyglet import clock
from pyglet.app import run
from pyglet.gl import *  # type: ignore
from pyglet.window import Window, key

from slender import *
from utils import shapes
from utils.drawables import DirectionalLight, Material, Model, PointLight, SpotLight
from utils.scene_graph import SceneGraph

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

WIDTH = 1366
HEIGHT = 768


class Controller(Window):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.time = 0

        # Teclas de movimiento
        self.left = False
        self.right = False
        self.up = False
        self.down = False

        self.pipeline = None
        self.textures = {}

        # Listas de objetos del mapa (se llenan en init_mapa)
        self.campfires = []
        self.houses = []
        self.notes = []
        self.trees = []

        # Colisiones y progreso de partida (Etapa C)
        self.collision_manager = None
        self.notes_collected = 0
        self.game_state = "CINEMATICA"

        # IA del Summoner y zonas seguras en fogatas (Etapa D)
        self.enemy_state = "ACECHANDO"
        self.enemy_direction = 1
        self.in_safe_zone = False

        # Cinemática inicial (curva de Bézier) y HUD 2D (Etapa E)
        self.cinematic_t = 0.0
        self.hud = {}

        # Dirección horizontal del jugador (1 = derecha, -1 = izquierda)
        self.direction = 1

        # Variable para pausa
        self.paused = False

        # Variable para el dt
        self.dt = 0

        # Variable para el toggle de la luz (tecla F) y posición del mouse para linterna 360°
        self.light = True
        self.mouse_x = WIDTH / 2.0
        self.mouse_y = HEIGHT * 0.75  # parte apuntando hacia adelante (-Z)


if __name__ == "__main__":

    controller = Controller(WIDTH, HEIGHT, "Slender?")

    # Inicializa shaders y diccionario controller.textures (slender.py)
    init_controller(controller)

    # Cámara 2.5D inclinada 50° mirando hacia abajo desde atrás del jugador
    top_camera = MyCam(np.array([0.0, 4.5, 3.8]))
    top_camera.pitch = -np.radians(50.0)
    top_camera.resize(WIDTH, HEIGHT)
    top_camera.update()

    # --- 0. PISO (shapes.Square oficial acostado en XZ, tile oscuro (1, 4) de tileset.png 11x7) ---
    ground_mesh = Model(
        shapes.Square["position"],
        get_sprite_uv(col=1, gl_row=4, cols=11, rows=7),
        index_data=shapes.Square["indices"],
        normal_data=shapes.Square["normal"],
    )

    # --- 1. MESH BASE (imágenes completas sin recorte: casas, etc.) ---
    base_mesh = Model(
        GroundedSquare["position"],
        GroundedSquare["uv"],
        index_data=GroundedSquare["indices"],
        normal_data=GroundedSquare["normal"],
    )

    # Models estáticos recortados desde sus sprite sheets (1 cuadro fijo)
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

    # Animación de las 3 fogatas (Custom Fires-Mild.png: 12 cols x 1 fila)
    campfire_frames = crear_animacion(12, 1, gl_row=0, num_frames=12, pipeline=controller.pipeline)

    # --- 2. MODELS DEL PERSONAJE PRINCIPAL (player_sheet.png: 12 cols x 2 filas, 24x32) ---
    # Idle = fila 1 (arriba en OpenGL, 12 cuadros), Walk = fila 0 (abajo, 12 cuadros)
    player_idle = crear_animacion(12, 2, gl_row=1, num_frames=12, pipeline=controller.pipeline)
    player_walk = crear_animacion(12, 2, gl_row=0, num_frames=12, pipeline=controller.pipeline)

    # --- 3. MODELS DEL ENEMIGO (enemy_sheet.png: 6 cols x 2 filas, 24x44) ---
    # Idle = fila 1 (arriba en OpenGL, 6 cuadros), Move = fila 0 (abajo, 6 cuadros)
    enemy_idle = crear_animacion(6, 2, gl_row=1, num_frames=6, pipeline=controller.pipeline)
    enemy_walk = crear_animacion(6, 2, gl_row=0, num_frames=6, pipeline=controller.pipeline)

    # Material mate base requerido por shaders/textured_mesh_lit.frag (como en aux10/P5.py)
    mat = Material(ambient=[1.0, 1.0, 1.0], diffuse=[1.0, 1.0, 1.0], specular=[0.05, 0.05, 0.05], shininess=8.0)

    # El grafo de escena oficial del curso, con su cámara por defecto
    # Orden: primero luces (night_light, flashlight, player_light, campfires) y luego el resto del mundo
    world = SceneGraph(top_camera)

    # 1. Luz direccional nocturna casi negra (no se ve al enemigo sin alumbrarlo)
    world.add_node(
        "night_light",
        light=DirectionalLight(
            ambient=[0.015, 0.015, 0.02],
            diffuse=[0.01, 0.01, 0.015],
            specular=[0.0, 0.0, 0.0],
        ),
        pipeline=controller.pipeline,
        rotation=[-np.pi / 4, 0.0, 0.0],
    )

    # 2. Linterna 360° blanca fuerte y de largo alcance (estilo T2)
    world.add_node(
        "flashlight",
        light=SpotLight(
            ambient=[0.0, 0.0, 0.0],
            diffuse=[3.0, 3.0, 3.0],
            specular=[0.05, 0.05, 0.05],
            constant=1.0,
            linear=0.03,
            quadratic=0.006,
            cutOff=0.95,
            outerCutOff=0.85,
        ),
        pipeline=controller.pipeline,
        position=[0.0, 0.9, 0.0],
        rotation=[0.18, np.pi, 0.0],
    )

    # 2b. Luz puntual corta alrededor del jugador (ilumina al propio personaje y notas cercanas)
    world.add_node(
        "player_light",
        light=PointLight(
            ambient=[0.06, 0.06, 0.08],
            diffuse=[1.3, 1.35, 1.45],
            specular=[0.0, 0.0, 0.0],
            constant=1.0,
            linear=0.55,
            quadratic=0.65,
        ),
        pipeline=controller.pipeline,
        position=[0.0, 0.9, 0.45],
    )

    # 3. Grupo de fogatas (cada una llevará su PointLight cálida en init_mapa)
    world.add_node("campfires")

    # Jugador (cull_face=False para poder voltear con scale.x negativo)
    world.add_node(
        "player",
        mesh=player_idle[0],
        texture=controller.textures["warden"],
        material=mat,
        pipeline=controller.pipeline,
        position=[0.0, 0.0, 0.0],
        rotation=[-np.radians(36), 0.0, 0.0],
        scale=[1.0, 1.4, 1.0],
        cull_face=False,
    )

    # Piso horizontal: shapes.Square nace vertical en XY, así que se rota -90° en X para acostarlo en XZ
    world.add_node(
        "ground",
        mesh=ground_mesh,
        texture=controller.textures["tileset"],
        material=mat,
        pipeline=controller.pipeline,
        position=[0.0, 0.0, 0.0],
        rotation=[-np.pi / 2, 0.0, 0.0],
        scale=[60.0, 60.0, 1.0],
    )

    # Genera fogatas (+ PointLights), casas, 8 notas y 24 árboles en el grafo (slender.py)
    meshes = {
        "base": base_mesh,
        "tree": tree_mesh,
        "campfire": campfire_frames[0],
        "note": note_mesh,
    }
    init_mapa(world, controller, meshes)
    init_colliders(controller)
    init_hud(controller)
    update_cinematic(top_camera, controller)

    world.add_node(
        "enemy",
        mesh=enemy_idle[0],
        texture=controller.textures["summoner"],
        material=mat,
        pipeline=controller.pipeline,
        position=[8.0, 0.0, -8.0],
        rotation=[-np.radians(36), 0.0, 0.0],
        scale=[1.1, 2.0, 1.0],
        cull_face=False,
    )

    world.update()

    # ============================= on_key_press ============================
    @controller.event
    def on_key_press(symbol, modifiers):

        # Pausar con "p"
        if symbol == key.P:
            controller.paused = not controller.paused

        # Toggle de luz con "f"
        if symbol == key.F:
            controller.light = not controller.light

        # Saltar cinemática inicial con "space"
        if symbol == key.SPACE and controller.game_state == "CINEMATICA":
            controller.cinematic_t = 1.0
            controller.game_state = "JUGANDO"
            update_camera(top_camera, 0, world)

        # Reiniciar partida con "r"
        if symbol == key.R:
            reset_game(world, controller)

        if symbol == key.A or symbol == key.LEFT:
            controller.left = True

        if symbol == key.D or symbol == key.RIGHT:
            controller.right = True

        if symbol == key.W or symbol == key.UP:
            controller.up = True

        if symbol == key.S or symbol == key.DOWN:
            controller.down = True

    # ============================ on_key_release ============================
    @controller.event
    def on_key_release(symbol, modifiers):

        if symbol == key.A or symbol == key.LEFT:
            controller.left = False

        if symbol == key.D or symbol == key.RIGHT:
            controller.right = False

        if symbol == key.W or symbol == key.UP:
            controller.up = False

        if symbol == key.S or symbol == key.DOWN:
            controller.down = False

    @controller.event
    def on_mouse_motion(x, y, dx, dy):
        controller.mouse_x = x
        controller.mouse_y = y

    # ============================ update() ============================
    def update(dt):
        if controller.paused:
            return

        controller.time += dt
        controller.dt = dt

        # Cinemática inicial (curva de Bézier) vs partida activa
        if controller.game_state == "CINEMATICA":
            update_cinematic(top_camera, controller)
            world["enemy"]["mesh"] = enemy_idle[int(controller.time * 8) % len(enemy_idle)]
        elif controller.game_state == "JUGANDO":
            update_player(world, controller)
            resolve_collisions(world, controller)
            update_notes(world, controller)
            if controller.game_state == "JUGANDO":
                update_enemy(world, controller, enemy_idle, enemy_walk)
            update_camera(top_camera, dt, world)
        else:
            world["enemy"]["mesh"] = enemy_idle[int(controller.time * 8) % len(enemy_idle)]
            update_camera(top_camera, dt, world)

        update_lights(world, controller)

        # Toggle de linterna para el fragment shader (igual que en tarea2.py)
        controller.pipeline.use()
        controller.pipeline["u_toggleLight"] = controller.light

        # Animación del jugador (walk si se mueve y está jugando, idle si está quieto)
        se_mueve = (controller.game_state == "JUGANDO") and (
            controller.left or controller.right or controller.up or controller.down
        )
        if se_mueve:
            frames = player_walk
        else:
            frames = player_idle
        world["player"]["mesh"] = frames[int(controller.time * 10) % len(frames)]

        # Animación del fuego de las 3 fogatas (desfasadas entre sí)
        for i in range(len(controller.campfires)):
            cf = controller.campfires[i]
            idx_cf = (int(controller.time * 10) + i * 4) % len(campfire_frames)
            world[cf["sprite"]]["mesh"] = campfire_frames[idx_cf]

        world.update()

    # ============================ on_draw() ============================
    @controller.event
    def on_draw():

        glClearColor(0.01, 0.01, 0.015, 1.0)
        controller.clear()

        glEnable(GL_DEPTH_TEST)

        glEnable(GL_BLEND)

        glBlendFunc(
            GL_SRC_ALPHA,
            GL_ONE_MINUS_SRC_ALPHA
        )
        world.draw()
        draw_hud(controller)

    clock.schedule_interval(
        update,
        1 / 60
    )

    run()
