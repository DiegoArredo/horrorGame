#version 330

// Campos de entrada y salida del vertex shader
in vec3 position;
in vec2 texCoord;
in vec3 normal;

out vec2 fragTexCoord;
out vec3 fragNormal;
out vec3 fragPos;

// Uniforms del vertex shader
uniform mat4 u_model = mat4(1.0);
uniform mat4 u_view = mat4(1.0);
uniform mat4 u_projection = mat4(1.0);

void main()
{
    fragPos = vec3(u_model * vec4(position, 1.0));
    fragNormal = mat3(transpose(inverse(u_model))) * normal;
    fragTexCoord = texCoord;
    gl_Position = u_projection * u_view * u_model * vec4(position, 1.0f);
}
