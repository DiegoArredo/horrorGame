import os

import numpy as np
from pyglet.gl import * #type: ignore

from myUtils import myShapes
from utils import shapes
from utils.camera import FreeCamera
from utils.drawables import Model, Texture
from utils.helpers import init_pipeline
# ============================ COMPLETAR a continuación ============================

# init_enemies recibe un grafo de escena y el controlador
# Esta función no entrega nada pero agrega a los enemigos en
# sus posiciones iniciales al grafo de escena y al controlador

def init_enemies(world, controller):
    # CONSIDERACIONES:
    # - Recuerde que deben existir al menos dos tipos de enemigos distintos,
    #   estos se diferenciarán por su textura.
    # - Los enemigos deben estar organizados en filas y columnas como se muestra en el enunciado
    # - Para la geometría puede utilizar un cubo, como el que está en el archivo shapes @aux6!
    # - Puede utilizar la función vista en el auxiliar get_atlas_uv()!
    # - Se le recomienda mantener una lista de los enemigos en el controlador, para mantener sus nombres, su posicion y su estado (alive/dead)

    #uvs
    uv_white_enemy = get_atlas_uv(xoffset=0,yoffset=1, atlas=controller.atlas)
    uv_red_enemy = get_atlas_uv(xoffset=1,yoffset=0, atlas=controller.atlas)
    uv_yellow_enemy = get_atlas_uv(xoffset=1,yoffset=1, atlas=controller.atlas)
    uv_green_enemy = get_atlas_uv(xoffset=0,yoffset=0, atlas=controller.atlas)
    
    #meshs
    white_enemy_mesh = Model(
            shapes.Cube["position"],
            uv_white_enemy * 6,
            index_data=shapes.Cube["indices"],
            normal_data=shapes.Cube["normal"]
        )
    
    red_enemy_mesh = Model(
            shapes.Cube["position"],
            uv_red_enemy * 6,
            index_data=shapes.Cube["indices"],
            normal_data=shapes.Cube["normal"]
        )
    
    yellow_enemy_mesh = Model(
            shapes.Cube["position"],
            uv_yellow_enemy * 6,
            index_data=shapes.Cube["indices"],
            normal_data=shapes.Cube["normal"]
        )
    
    green_enemy_mesh = Model(
            shapes.Cube["position"],
            uv_green_enemy * 6,
            index_data=shapes.Cube["indices"],
            normal_data=shapes.Cube["normal"]
        )

    #agregar enemigos como un nodo a world
    world.add_node(
        "enemies",
        mesh=None,
        texture=None,
        pipeline=controller.pipeline
    )

    for i in range(7):
        #red_enemies
        world.add_node(
            attach_to="enemies",    
            name=f"red_enemy_{i}",
            mesh=red_enemy_mesh,
            texture=controller.atlas,
            pipeline=controller.pipeline
        )
        world[f"red_enemy_{i}"]["position"] = [i*2-6, 0, -12]
        controller.enemies.append({
            "name": f"red_enemy_{i}",
            "position": [i*2-6, 0, -12],
            "alive": True
        })
        #white_enemies
        world.add_node(
            attach_to="enemies",
            name=f"white_enemy_{i}",
            mesh=white_enemy_mesh,
            texture=controller.atlas,
            pipeline=controller.pipeline
        )
        world[f"white_enemy_{i}"]["position"] = [i*2-6, 0, -10]
        controller.enemies.append({
            "name": f"white_enemy_{i}",
            "position": [i*2-6, 0, -10],
            "alive": True
        })
        #green_enemies
        world.add_node(
            attach_to="enemies",
            name=f"green_enemy_{i}",
            mesh=green_enemy_mesh,
            texture=controller.atlas,
            pipeline=controller.pipeline
        )
        world[f"green_enemy_{i}"]["position"] = [i*2-6, 0, -8]
        controller.enemies.append({
            "name": f"green_enemy_{i}",
            "position": [i*2-6, 0, -8],
            "alive": True
        })
        #yellow_enemies
        world.add_node(
            attach_to="enemies",
            name=f"yellow_enemy_{i}",
            mesh=yellow_enemy_mesh,
            texture=controller.atlas,
            pipeline=controller.pipeline
        )
        world[f"yellow_enemy_{i}"]["position"] = [i*2-6, 0, -6]
        controller.enemies.append({
            "name": f"yellow_enemy_{i}",
            "position": [i*2-6, 0, -6],
            "alive": True
        })

    




# shoot recibe la posicion de la nave, un grafo de escena, la geometría de una bala y el controlador
# Esta función es llamada cuando el usuario presiona SPACE (vea el archivo principal para corroborarlo)
# En esta función se debe crear una bala en la posición de la cámara y agregarla al grafo de escena y el controlador
def shoot(ship_position, world, bullet_mesh, controller):
    # CONSIDERACIONES
    # - Se le recomienda mantener una lista "bullets" en el controlador con las balas para mantener los nombres de las balas, su posicion y su estado (alive/dead)
    
    #Visual
    world.add_node(
        attach_to="bullets",
        name=f"bullet_{controller.bullet_counter}",
        mesh=bullet_mesh,
        texture=controller.atlas,
        pipeline=controller.pipeline
    )
    world[f"bullet_{controller.bullet_counter}"]["position"] = ship_position
    world[f"bullet_{controller.bullet_counter}"]["scale"] = [0.25, 0.25, 0.5]

    #Controller
    controller.bullets.append({
        "name": f"bullet_{controller.bullet_counter}",
        "position": ship_position,
        "alive": True
    })

    controller.bullet_counter += 1
    




# update_ship recibe el grafo de escena y el controlador
# Esta función se llamará en cada frame y debe actualizar la posición de la nave de acuerdo al input del usuario
def update_ship(world, controller):
    # CONSIDERACIONES
    # - Utilice las variables booleanas controller.left y controller.right estas indican cuando se presionan las teclas
    # - Recuerde las limitantes del movimiento de la nave indicadas en el enunciado
    
    if controller.left:
        world["ship"]["position"][0] = np.clip(world["ship"]["position"][0] - 0.1, -6.0, 6.0)

    if controller.right:
        world["ship"]["position"][0] = np.clip(world["ship"]["position"][0] + 0.1, -6.0, 6.0)

  




# update_enemies recibe un grafo de escena y un controlador
# Esta función se llamará en cada frame y debe actualizar la posicion de los enemigos vivos
# Debe reproducir el movimiento demostrado en el enunciado
def update_enemies(world, controller):
    # CONSIDERACION
    # - Se le recomienda actualizar primero la lista en el controlador y luego copiar eso al grafo de escena!
    # - Se deberá imitar el movimiento indicado en el enunciado

    cambio_direccion = False
    for enemy in controller.enemies:
        if enemy["alive"]:
            enemy["position"] = world.find_position(enemy["name"])
            if enemy["position"][0] > 10.0 or enemy["position"][0] < -10.0:
                cambio_direccion = True
        else:
            world[enemy["name"]]["scale"] = np.array([0, 0, 0])
    if cambio_direccion:
        controller.direction *= -1
        world["enemies"]["position"][2] += 0.5

    world["enemies"]["position"][0] += controller.direction * 0.01

            




# update_bullets recibe un grafo de escena y el controlador
# Esta función se llamará en cada frame y actualiza la posición y el estado de las balas vivas
# Además revisa si una bala ha colisionado con un enemigo, actualizando la bala y el enemigo
def update_bullets(world, controller):
    # CONSIDERACIONES
    # - Se le recomienda separar el movimiento de la bala de la detección de colisión para mayor claridad
    # - Se le recomienda actualizar primero las listas en el controlador y luego el grafo de escena
    # - Puede utilizar la función dada "check_collision" que recibe una bala y un enemigo (revise el formato en que recibe)
    # - Encuentre una forma de "eliminar" las balas y enemigos muertos, hay varias formas...

    
    for bullet in controller.bullets:
        if bullet["alive"]:

            bullet["position"]= bullet["position"] + np.array([0, 0, -0.2])
            if bullet["position"][2] < -15:
                bullet["alive"] = False
                bullet["position"] = np.array([0, 0, 200])
            
            for enemy in controller.enemies:
                if enemy["alive"]:
                    if check_collision(bullet, enemy):
                        bullet["alive"] = False
                        bullet["position"] = np.array([0, 0, 200])
                        enemy["alive"] = False
                        #se actualiza la vista en update_enemy, ahi se verefica si está alive
                       #usando el controller (lo tenía aca pero es mas ordenado tenerlo en update_enemy)

        world[bullet["name"]]["position"] = bullet["position"]


# update_player actualiza la posición (X, Z) y dirección del jugador con WASD
# (adaptación directa de update_ship de la Tarea 2 al plano horizontal XZ)
def update_player(world, controller):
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


# update_camera mantiene la cámara inclinada siguiendo al jugador (como en T2)
def update_camera(camera, dt, world):
    player_pos = world["player"]["position"]
    camera.position = player_pos + np.array([0.0, 4.5, 3.8], dtype=np.float32)
    camera.update()


# ============================ FUNCIONES DADAS ============================

# init_controller inicializa el pipeline y el diccionario de texturas pixel art
def init_controller(controller):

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
    }


# Versión general de get_atlas_uv para cualquier sprite sheet de cols x rows cuadros
def get_sprite_uv(col, gl_row, cols, rows):
    dx = 1.0 / cols
    dy = 1.0 / rows
    return [
        dx * col,       dy * gl_row,
        dx * (col + 1), dy * gl_row,
        dx * (col + 1), dy * (gl_row + 1),
        dx * col,       dy * (gl_row + 1),
    ]


# Crea la lista de Model (1 por cuadro) usando siempre myShapes.GroundedSquare,
# ya inicializados en GPU para poder cambiar world[nodo]["mesh"] en update().
def crear_animacion(cols, rows, gl_row, num_frames, pipeline):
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
        self.direction = np.array([0,0,0])
        self.speed = 2

    def time_update(self, dt):
        self.update()
        dir = self.direction[0]*self.forward + self.direction[1]*self.right
        dir_norm = np.linalg.norm(dir)
        if dir_norm:
            dir /= dir_norm
        self.position += dir*self.speed*dt
        self.focus = self.position + self.forward




# check_collision recibe una bala y un enemigo
# entrega un valor booleano indicando si los dos objetos se encuentran colisionando
# IMPORTANTE: bullet y enemy DEBEN ser diccionarios y tener al menos un campo "position".
# Por ejemplo:
# {
# "position" : [2, 3, 4],
# "name" : "enemy 1",
# "alive" : True
# }
def check_collision(bullet, enemy):

    bx, by, bz = bullet["position"]
    ex, ey, ez = enemy["position"]

    bw, bh, bd = [0.5, 0.5, 0.5]
    ew, eh, ed = [0.8, 0.8, 0.8]

    bullet_min_x = bx - bw / 2
    bullet_max_x = bx + bw / 2

    bullet_min_y = by - bh / 2
    bullet_max_y = by + bh / 2

    bullet_min_z = bz - bd / 2
    bullet_max_z = bz + bd / 2

    enemy_min_x = ex - ew / 2
    enemy_max_x = ex + ew / 2

    enemy_min_y = ey - eh / 2
    enemy_max_y = ey + eh / 2

    enemy_min_z = ez - ed / 2
    enemy_max_z = ez + ed / 2

    collision_x = (
        bullet_min_x <= enemy_max_x and
        bullet_max_x >= enemy_min_x
    )

    collision_y = (
        bullet_min_y <= enemy_max_y and
        bullet_max_y >= enemy_min_y
    )

    collision_z = (
        bullet_min_z <= enemy_max_z and
        bullet_max_z >= enemy_min_z
    )

    return collision_x and collision_y and collision_z
