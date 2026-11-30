#version 330

// ============================================================================
// tarea3.frag — ETAPA 2 (textura + luz ambiental clara para inspección + discard)
//
// [ORIGEN]
//   - Estructura y textura: tarea2.frag (T2).
//   - Descarte alfa: shaders/textured_mesh.frag (docente), umbral 0.1.
// [NOTA ETAPA 2] Usamos u_ambient = (0.78, 0.80, 0.88) para poder revisar con
//                claridad el mapa tileset y todos los sprites. En la Etapa 3
//                oscureceremos el bosque e integraremos la linterna 360° + fogatas.
// ============================================================================

in vec2 fragTexCoord;
in vec3 fragPos;
in vec3 fragNormal;

out vec4 outColor;

uniform sampler2D u_texture;
uniform vec3 u_ambient = vec3(0.78, 0.80, 0.88);

void main()
{
    vec4 texel = texture(u_texture, fragTexCoord);

    // Descarta fragmentos transparentes para que los billboards no bloqueen el Z-buffer
    if (texel.a < 0.1)
        discard;

    outColor = vec4(texel.rgb * u_ambient, texel.a);
}
