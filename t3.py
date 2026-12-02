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

        # Pipeline y diccionario de texturas
        self.pipeline = None
        self.textures = {}

        # Listas de objetos del mapa
        self.campfires = []
        self.houses = []
        self.notes = []
        self.trees = []

        # Colisiones y estado del juego
        self.collision_manager = None
        self.notes_collected = 0
        self.game_state = "CINEMATICA"

        # Estado del enemigo y zona segura
        self.enemy_state = "ACECHANDO"
        self.enemy_direction = 1
        self.in_safe_zone = False

        # Tiempo de la cinematica inicial y textos del HUD
        self.cinematic_t = 0.0
        self.hud = {}

        # Direccion del jugador (1 derecha, -1 izquierda)
        self.direction = 1

        # Variable para pausa
        self.paused = False

        # Variable para el dt
        self.dt = 0

        # Toggle de luz (tecla F) y posicion del mouse para la linterna
        self.light = True
        self.mouse_x = WIDTH / 2.0
        self.mouse_y = HEIGHT * 0.75


if __name__ == "__main__":

    controller = Controller(WIDTH, HEIGHT, "ASHLIGHT - THE EIGHT NOTES")

    # Inicializa el pipeline y carga todas las texturas
    init_controller(controller)

    # Camara 2.5D inclinada 50 grados siguiendo al jugador
    top_camera = MyCam(np.array([0.0, 4.5, 3.8]))
    top_camera.pitch = -np.radians(50.0)
    top_camera.resize(WIDTH, HEIGHT)
    top_camera.update()

    # Geometria del suelo usando shapes.Square y el tile de tierra de tileset.png
    ground_mesh = Model(
        shapes.Square["position"],
        get_sprite_uv(col=1, gl_row=4, cols=11, rows=7),
        index_data=shapes.Square["indices"],
        normal_data=shapes.Square["normal"],
    )

    # Animaciones de fogatas, jugador y enemigo (lista de Model, uno por cuadro)
    campfire_frames = crear_animacion(12, 1, gl_row=0, num_frames=12, pipeline=controller.pipeline)

    player_idle = crear_animacion(12, 2, gl_row=1, num_frames=12, pipeline=controller.pipeline)
    player_walk = crear_animacion(12, 2, gl_row=0, num_frames=12, pipeline=controller.pipeline)

    enemy_idle = crear_animacion(6, 2, gl_row=1, num_frames=6, pipeline=controller.pipeline)
    enemy_walk = crear_animacion(6, 2, gl_row=0, num_frames=6, pipeline=controller.pipeline)

    # Material base para los objetos con iluminacion
    mat = Material(
        ambient=[1.0, 1.0, 1.0],
        diffuse=[1.0, 1.0, 1.0],
        specular=[0.05, 0.05, 0.05],
        shininess=8.0,
    )

    # Grafo de escena (primero se agregan las luces y luego los objetos)
    world = SceneGraph(top_camera)

    # Luz direccional nocturna muy tenue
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

    # Linterna del jugador (SpotLight apuntada con el mouse)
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

    # Luz puntual corta alrededor del jugador para poder verlo en la oscuridad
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

    # Nodo padre de las fogatas
    world.add_node("campfires")

    # Nodo del jugador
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

    # Nodo del suelo (rotado -90 grados en X para quedar horizontal)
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

    # Crea fogatas, casas, notas, arboles, colliders y HUD
    init_mapa(world, controller, campfire_frames)
    init_colliders(controller)
    init_hud(controller)
    update_cinematic(top_camera, controller)

    # Nodo del enemigo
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

    # Controles de teclado al presionar
    @controller.event
    def on_key_press(symbol, modifiers):

        # Pausar con P
        if symbol == key.P:
            controller.paused = not controller.paused

        # Prender/apagar linterna con F
        if symbol == key.F:
            controller.light = not controller.light

        # Saltar cinematica inicial con SPACE
        if symbol == key.SPACE and controller.game_state == "CINEMATICA":
            controller.cinematic_t = 1.0
            controller.game_state = "JUGANDO"
            update_camera(top_camera, 0, world)

        # Reiniciar partida con R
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

    # Controles de teclado al soltar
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

    # Posicion del mouse para apuntar la linterna
    @controller.event
    def on_mouse_motion(x, y, dx, dy):
        controller.mouse_x = x
        controller.mouse_y = y

    # Actualizacion por frame
    def update(dt):
        if controller.paused:
            return

        controller.time += dt
        controller.dt = dt

        if controller.game_state == "CINEMATICA":
            update_cinematic(top_camera, controller)
            frame_enemigo = int(controller.time * 8) % len(enemy_idle)
            world["enemy"]["mesh"] = enemy_idle[frame_enemigo]

        elif controller.game_state == "JUGANDO":
            update_player(world, controller)
            resolve_collisions(world, controller)
            update_notes(world, controller)
            if controller.game_state == "JUGANDO":
                update_enemy(world, controller, enemy_idle, enemy_walk)
            update_camera(top_camera, dt, world)

        else:
            frame_enemigo = int(controller.time * 8) % len(enemy_idle)
            world["enemy"]["mesh"] = enemy_idle[frame_enemigo]
            update_camera(top_camera, dt, world)

        update_lights(world, controller)

        # Toggle de luz para el fragment shader
        controller.pipeline.use()
        controller.pipeline["u_toggleLight"] = controller.light

        # Animacion del jugador (camina si se esta moviendo en partida)
        esta_caminando = False
        if controller.game_state == "JUGANDO":
            if controller.left or controller.right or controller.up or controller.down:
                esta_caminando = True

        if esta_caminando:
            frames = player_walk
        else:
            frames = player_idle
        frame_jugador = int(controller.time * 10) % len(frames)
        world["player"]["mesh"] = frames[frame_jugador]

        # Animacion de las 3 fogatas
        for i in range(len(controller.campfires)):
            cf = controller.campfires[i]
            idx_cf = (int(controller.time * 10) + i * 4) % len(campfire_frames)
            world[cf["sprite"]]["mesh"] = campfire_frames[idx_cf]

        world.update()

    # Dibujado por frame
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
