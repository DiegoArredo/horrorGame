#version 330

// ============================================================================
// tarea3.frag — ETAPA B: Múltiples luces simultáneas + Atenuación cuadrática
//
// [ORIGEN] Copia directa de `shaders/textured_mesh_lit.frag` (equipo docente / Aux 10),
//          combinada con tu cono `smoothstep` y `u_toggleLight` de `tarea2.frag`.
// [CAMBIOS MÍNIMOS RESPECTO A textured_mesh_lit.frag]:
//   1. `uniform bool u_toggleLight` (de tarea2.frag) para prender/apagar la linterna con F.
//   2. En computeSpotLight: `normalize(fragPos - light.position)` + `smoothstep` (de tarea2.frag).
//   3. En difusa de PointLight y SpotLight: `abs(dot(...))` para iluminar billboards desde 360°.
//   4. Umbral de descarte por transparencia: `texel.a < 0.1`.
// ============================================================================

in vec3 fragPos;
in vec2 fragTexCoord;
in vec3 fragNormal;

out vec4 outColor;

// Material (idéntico a shaders/textured_mesh_lit.frag)
struct Material {
    vec3 diffuse;
    vec3 ambient;
    vec3 specular;
    float shininess;
};

uniform Material u_material;
uniform sampler2D u_texture;
uniform vec3 u_viewPos;
uniform bool u_toggleLight = true;  // [T2] toggle de la linterna con tecla F

// Luz direccional nocturna
struct DirectionalLight {
    vec3 direction;
    vec3 ambient;
    vec3 diffuse;
    vec3 specular;
};

uniform DirectionalLight u_dirLight;

// Luces puntuales (Fogatas con atenuación cuadrática)
const int MAX_POINT_LIGHTS = 16;
uniform int u_numPointLights;

struct PointLight {
    vec3 position;
    vec3 ambient;
    vec3 diffuse;
    vec3 specular;
    float constant;
    float linear;
    float quadratic;
};

uniform PointLight u_pointLights[MAX_POINT_LIGHTS];

// Luz foco / Spotlight (Linterna 360° con atenuación cuadrática)
const int MAX_SPOT_LIGHTS = 16;
uniform int u_numSpotLights;

struct SpotLight {
    vec3 position;
    vec3 direction;
    vec3 ambient;
    vec3 diffuse;
    vec3 specular;
    float constant;
    float linear;
    float quadratic;
    float cutOff;
    float outerCutOff;
};

uniform SpotLight u_spotLights[MAX_SPOT_LIGHTS];

vec3 computeDirectionalLight(vec3 normal, vec3 viewDir, DirectionalLight light) {
    vec3 ambient = light.ambient * u_material.ambient;
    float diff = max(dot(normal, normalize(light.direction)), 0.0f);
    vec3 diffuse = light.diffuse * (diff * u_material.diffuse);

    vec3 halfwayDir = normalize(normalize(light.direction) + viewDir);
    float spec = pow(max(dot(normal, halfwayDir), 0.0f), u_material.shininess);
    vec3 specular = light.specular * (spec * u_material.specular);

    return (ambient + diffuse + specular);
}

vec3 computePointLight(vec3 normal, vec3 viewDir, PointLight light) {
    vec3 lightVec = light.position - fragPos;
    float distance = length(lightVec);
    float attenuation = 1.0f / (light.constant + light.linear * distance + light.quadratic * distance * distance);

    vec3 ambient = light.ambient * u_material.ambient;

    // abs(dot) permite iluminar billboards planos por delante y por detrás (360°)
    vec3 lightDir = normalize(lightVec);
    float diff = abs(dot(normal, lightDir));
    vec3 diffuse = light.diffuse * (diff * u_material.diffuse);

    vec3 halfwayDir = normalize(lightDir + viewDir);
    float spec = pow(max(dot(normal, halfwayDir), 0.0f), u_material.shininess);
    vec3 specular = light.specular * (spec * u_material.specular);

    return (ambient + diffuse + specular) * attenuation;
}

vec3 computeSpotLight(vec3 normal, vec3 viewDir, SpotLight light) {
    vec3 lightVec = light.position - fragPos;
    float distance = length(lightVec);
    float attenuation = 1.0f / (light.constant + light.linear * distance + light.quadratic * distance * distance);

    vec3 ambient = light.ambient * u_material.ambient;

    vec3 lightDir = normalize(lightVec);
    float diff = abs(dot(normal, lightDir));
    vec3 diffuse = light.diffuse * (diff * u_material.diffuse);

    vec3 halfwayDir = normalize(lightDir + viewDir);
    float spec = pow(max(dot(normal, halfwayDir), 0.0f), u_material.shininess);
    vec3 specular = light.specular * (spec * u_material.specular);

    // Efecto foco tomado de tu tarea2.frag: vector desde la luz hacia el fragmento + smoothstep
    vec3 lightToFragment = normalize(fragPos - light.position);
    float angle = dot(lightToFragment, normalize(light.direction));
    float intensity = smoothstep(light.outerCutOff, light.cutOff, angle);

    return (ambient + diffuse + specular) * intensity * attenuation;
}

void main()
{
    vec4 texel = texture(u_texture, fragTexCoord);
    if (texel.a < 0.1)
        discard;

    vec3 normal = normalize(fragNormal);
    vec3 viewDir = normalize(u_viewPos - fragPos);

    vec3 result = vec3(0.0);

    // 1. Luz ambiental nocturna (DirectionalLight)
    result += computeDirectionalLight(normal, viewDir, u_dirLight);

    // 2. Luces puntuales cálidas de las Fogatas (PointLights)
    if (u_numPointLights > 0 && u_numPointLights <= MAX_POINT_LIGHTS) {
        for (int i = 0; i < u_numPointLights; i++)
            result += computePointLight(normal, viewDir, u_pointLights[i]);
    }

    // 3. Linterna 360° del jugador (SpotLight, prendida/apagada con tecla F)
    if (u_toggleLight && u_numSpotLights > 0 && u_numSpotLights <= MAX_SPOT_LIGHTS) {
        for (int i = 0; i < u_numSpotLights; i++)
            result += computeSpotLight(normal, viewDir, u_spotLights[i]);
    }

    outColor = vec4(result, 1.0f) * texel;
}
