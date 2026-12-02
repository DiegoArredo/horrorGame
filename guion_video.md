# Guión Video Explicativo — Tarea 3 CC3501 (`ASHLIGHT - THE EIGHT NOTES`)

- **Duración objetivo:** ~2 min 40 seg (**límite estricto del enunciado: 3 minutos**).
- **Formato pedido por `Tarea3.pdf`:** captura de pantalla con voz (no hace falta cámara), mostrando el juego corriendo y explicando la lógica general y dónde se ven las componentes técnicas (sin leer el código línea por línea).

---

## Bloque 1 — Presentación + Cinemática con Curva de Bézier (`0:00 – 0:30`)
**En pantalla:** Abre la terminal y corre `uv run python t3.py`. Deja correr completa la cinemática inicial de 6 segundos mientras la cámara vuela sobre el bosque hasta bajar al personaje.

**Qué decir:**
> "Hola, soy Diego Arredondo y esta es mi Tarea 3 de CC3501: **ASHLIGHT - THE EIGHT NOTES**, un juego de terror 2.5D en pixel art con cámara inclinada. El objetivo es recorrer un bosque de noche con una linterna y juntar 8 notas antes de que te atrape el enemigo.
>
> Lo primero que se ve al abrir el juego es el componente **Hardcore de Trayectorias Curvas**: la cámara hace un vuelo inicial siguiendo una curva de Bézier cúbica en 3D con la función `bezierCurve` que vimos en el auxiliar 11. Elegí el último punto de control `P3` igual a la posición exacta de la cámara de juego, así que al terminar los 6 segundos engancha directo con el jugador sin ningún corte brusco, y también se puede saltar con `SPACE`."

---

## Bloque 2 — Mapeo de Atlas, Animaciones y Grafo de Escena (`0:30 – 1:00`)
**En pantalla:** Camina en varias direcciones con `WASD` (gira izquierda y derecha para que se vea el cambio de animación Idle/Walk y el espejo), pasa cerca de una fogata animada y muestra árboles y una casa.

**Qué decir:**
> "Para el estilo visual implementé el componente **Mapeo de Texturas de un Atlas**. Todos los personajes, árboles, fogatas, notas y el piso se recortan desde sus sprite sheets usando `get_sprite_uv`, basado en `get_atlas_uv` de la Tarea 2. Para animar al jugador, al enemigo y a las fogatas, `crear_animacion` crea una lista de `Model` ya subidos a GPU y en cada frame voy cambiando el mesh del nodo en el `SceneGraph`.
>
> Todo el mapa —3 fogatas, 2 casas, 8 notas y 24 árboles— se genera en `init_mapa` dentro del `SceneGraph` oficial del curso, usando `shapes.Square` acostado para el suelo y un cuadrado propio con la base en `y = 0` (`GroundedSquare`) para que todos los sprites queden apoyados en el piso al inclinarlos hacia la cámara. Además uso `cull_face=False` para que el personaje no desaparezca al voltearlo con `scale.x` negativo."

---

## Bloque 3 — Múltiples Luces Simultáneas + Atenuación Cuadrática (`1:00 – 1:40`)
**En pantalla:** Mueve el mouse en círculos para mostrar la linterna en 360°, préndela y apágala un par de veces con `F`, y acércate a una fogata para mostrar el parpadeo naranja y cómo la luz cae con la distancia.

**Qué decir:**
> "El corazón visual del juego combina dos componentes de iluminación: **Múltiples fuentes de luz de distinto tipo en simultáneo** y **Luz posicional con atenuación cuadrática por distancia**.
>
> En `tarea3.frag` —que adapté desde `textured_mesh_lit.frag` del curso y mi foco `smoothstep` de la Tarea 2— están activas al mismo tiempo:
> 1. Una `DirectionalLight` nocturna muy tenue para dejar el bosque casi a oscuras.
> 2. Cuatro `PointLight`: tres en las fogatas con parpadeo usando seno y una luz corta alrededor del jugador para poder distinguirlo.
> 3. Una `SpotLight` para la linterna, que apunta en 360 grados hacia el cursor usando `arctan2` desde el centro de la ventana y se prende o apaga con `F`.
>
> Tanto las luces puntuales como la linterna aplican atenuación cuadrática física `1 / (kc + kl*d + kq*d^2)` por fragmento. Además cambié la difusa a `abs(dot)` para iluminar los sprites planos desde ambos lados y uso `discard` en píxeles transparentes para que no tapen objetos detrás en el Z-buffer."

---

## Bloque 4 — Colisiones AABB, Notas, Enemigo y Zonas Seguras (`1:40 – 2:15`)
**En pantalla:** Choca contra un tronco y deslízate contra la pared de una casa; recoge 1 o 2 notas (señalando el contador del HUD arriba a la izquierda); deja que el enemigo te persiga y métete a una fogata para que aparezca `"ZONA SEGURA"` y el enemigo huya; luego deja que te atrape (o presiona `R` para mostrar el reinicio).

**Qué decir:**
> "Para **Detección y Respuesta Discreta de Colisiones**, uso `CollisionManager` y cajas `AABB` de `utils/colliders.py` en el jugador, los troncos de árboles y las casas. En `resolve_collisions`, inspirado en el auxiliar 10, calculo la penetración en X y en Z por separado y empujo al jugador por el eje más corto, logrando que se deslice suave por las paredes y esquinas sin saltos.
>
> Las 8 notas flotan con seno y se recogen por distancia euclidiana, ocultándolas con `scale = [0, 0, 0]` como en la Tarea 2. Mientras tanto, el enemigo tiene una máquina de estados: acecha, te persigue más rápido y desde más lejos por cada nota que juntas, y si te atrapa pasas a `GAME OVER`. Como mecánica extra, las fogatas funcionan como **zonas seguras** que hacen huir al enemigo, y todo se muestra en un HUD 2D dibujado con `pyglet.text.Label` desactivando el depth test después de dibujar el mundo."

---

## Bloque 5 — Vistazo Rápido al Código + Bonus y Cierre (`2:15 – 2:40`)
**En pantalla:** Cambia rápidamente al editor mostrando de pasada `t3.py` (donde se arma el `SceneGraph` y el `update`), `slender.py` (lista rápida de funciones) y `tarea3.frag` (las 3 funciones de luz). *(No leas línea por línea, solo muestra la organización).*

**Qué decir:**
> *(Si ya integramos el audio de Etapa F, agrega esta frase: "Como bonus también integré audio con `pyglet.media`: ambiente nocturno, música de tensión cuando el enemigo se acerca, sonido al recoger notas y clic al usar la linterna.")*
>
> "En el código mantuve la misma arquitectura modular de la Tarea 2: `t3.py` arma la ventana, las luces y el `SceneGraph` (siempre agregando las luces primero para que suban sus uniforms antes de dibujar el mapa), `slender.py` tiene las funciones de mapa, colisiones, enemigo, Bézier y HUD, y `tarea3.frag` resuelve toda la iluminación.
>
> Con esto cumplo los módulos del menú técnico sumando más de los 6 puntos requeridos. ¡Muchas gracias!"

---

## Checklist rápido antes de grabar
- [ ] Probar el volumen del micrófono (y que el audio del juego no tape tu voz).
- [ ] Cronometrar un ensayo rápido: apuntar a **2:30 – 2:45** para quedar seguro bajo los **3:00 min**.
- [ ] Subir el video a YouTube (Oculto / No listado) o Google Drive (con permiso *"Cualquier persona con el enlace puede ver"*) y pegar el link en el `README.txt` final.
