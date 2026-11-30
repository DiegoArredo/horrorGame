# ==============================================================================
# myShapes.py — Primitivas que usa realmente el proyecto (versión limpia de utils/shapes.py)
# ==============================================================================

# Cuadrado centrado en (0, 0, 0) — tomado de utils/shapes.py (equipo docente).
# Lo usamos para el suelo (rotado -90° en X).
Square = {
    'position': [
        -0.5, -0.5, 0.0,
         0.5, -0.5, 0.0,
         0.5,  0.5, 0.0,
        -0.5,  0.5, 0.0],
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

# Cuadrado vertical con la base (pies) en y = 0 (pivote al centro horizontal).
# Sirve para TODAS las entidades (jugador, enemigo, árboles, casas, fogatas y notas).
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
