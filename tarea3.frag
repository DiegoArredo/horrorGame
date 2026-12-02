#version 330

in vec3 fragPos;
in vec2 fragTexCoord;
in vec3 fragNormal;

out vec4 outColor;

// Material
struct Material {
    vec3 diffuse;
    vec3 ambient;
    vec3 specular;
    float shininess;
};

uniform Material u_material;
uniform sampler2D u_texture;

// Camara y toggle de linterna (tecla F)
uniform vec3 u_viewPos;
uniform bool u_toggleLight = true;

// Luz direccional (ambiente nocturno)
struct DirectionalLight {
    vec3 direction;
    vec3 ambient;
    vec3 diffuse;
    vec3 specular;
};

uniform DirectionalLight u_dirLight;

// Luces puntuales (fogatas y luz cercana al jugador)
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

// Luz spotlight (linterna del jugador)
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
    // ambient
    vec3 ambient = light.ambient * u_material.ambient;

    // diffuse
    float diff = max(dot(normal, normalize(light.direction)), 0.0f);
    vec3 diffuse = light.diffuse * (diff * u_material.diffuse);

    // specular blinn phong
    vec3 halfwayDir = normalize(normalize(light.direction) + viewDir);
    float spec = pow(max(dot(normal, halfwayDir), 0.0f), u_material.shininess);
    vec3 specular = light.specular * (spec * u_material.specular);

    return (ambient + diffuse + specular);
}

vec3 computePointLight(vec3 normal, vec3 viewDir, PointLight light) {
    // atenuacion cuadratica por distancia
    vec3 lightVec = light.position - fragPos;
    float distance = length(lightVec);
    float attenuation = 1.0f / (light.constant + light.linear * distance + light.quadratic * distance * distance);

    // ambient
    vec3 ambient = light.ambient * u_material.ambient;

    // diffuse (abs para que los sprites planos se iluminen por ambos lados)
    vec3 lightDir = normalize(lightVec);
    float diff = abs(dot(normal, lightDir));
    vec3 diffuse = light.diffuse * (diff * u_material.diffuse);

    // specular blinn phong
    vec3 halfwayDir = normalize(lightDir + viewDir);
    float spec = pow(max(dot(normal, halfwayDir), 0.0f), u_material.shininess);
    vec3 specular = light.specular * (spec * u_material.specular);

    return (ambient + diffuse + specular) * attenuation;
}

vec3 computeSpotLight(vec3 normal, vec3 viewDir, SpotLight light) {
    // atenuacion cuadratica por distancia
    vec3 lightVec = light.position - fragPos;
    float distance = length(lightVec);
    float attenuation = 1.0f / (light.constant + light.linear * distance + light.quadratic * distance * distance);

    // ambient
    vec3 ambient = light.ambient * u_material.ambient;

    // diffuse
    vec3 lightDir = normalize(lightVec);
    float diff = abs(dot(normal, lightDir));
    vec3 diffuse = light.diffuse * (diff * u_material.diffuse);

    // specular blinn phong
    vec3 halfwayDir = normalize(lightDir + viewDir);
    float spec = pow(max(dot(normal, halfwayDir), 0.0f), u_material.shininess);
    vec3 specular = light.specular * (spec * u_material.specular);

    // efecto de foco usando smoothstep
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

    // luz direccional
    result += computeDirectionalLight(normal, viewDir, u_dirLight);

    // luces puntuales
    if (u_numPointLights > 0 && u_numPointLights <= MAX_POINT_LIGHTS) {
        for (int i = 0; i < u_numPointLights; i++)
            result += computePointLight(normal, viewDir, u_pointLights[i]);
    }

    // linterna (se prende/apaga con tecla F)
    if (u_toggleLight && u_numSpotLights > 0 && u_numSpotLights <= MAX_SPOT_LIGHTS) {
        for (int i = 0; i < u_numSpotLights; i++)
            result += computeSpotLight(normal, viewDir, u_spotLights[i]);
    }

    outColor = vec4(result, 1.0f) * texel;
}
