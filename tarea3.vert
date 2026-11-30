#version 330

// [ORIGEN] Base: tarea2.vert (equipo docente T2 / shaders/textured_mesh_lit.vert).
// Comentarios en ASCII puro para compatibilidad con open() sin encoding en utils/helpers.py (Windows cp1252).

in vec3 position;
in vec2 texCoord;
in vec3 normal;

out vec2 fragTexCoord;
out vec3 fragNormal;
out vec3 fragPos;

uniform mat4 u_model = mat4(1.0);
uniform mat4 u_view = mat4(1.0);
uniform mat4 u_projection = mat4(1.0);

uniform vec2 u_uvScale = vec2(1.0, 1.0);
uniform vec2 u_uvOffset = vec2(0.0, 0.0);

void main()
{
    fragPos = vec3(u_model * vec4(position, 1.0));
    fragNormal = mat3(transpose(inverse(u_model))) * normal;
    fragTexCoord = texCoord * u_uvScale + u_uvOffset;
    gl_Position = u_projection * u_view * u_model * vec4(position, 1.0f);
}
