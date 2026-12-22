#version 330
#extension GL_ARB_separate_shader_objects : require

uniform sampler2D InSampler;

layout(std140) uniform SamplerInfo {
    vec2 OutSize;
    vec2 InSize;
};

// Close to dying: the colour goes, the edges close in and double.

layout(location = 0) in vec2 texCoord;
layout(location = 0) out vec4 fragColor;

void main() {
    vec2 mid = texCoord - 0.5;
    float v = smoothstep(0.10, 0.62, length(mid));
    vec2 off = mid * v * 0.022;
    vec3 c = vec3(texture(InSampler, texCoord + off).r, texture(InSampler, texCoord).g, texture(InSampler, texCoord - off).b);
    float l = dot(c, vec3(0.3, 0.59, 0.11));
    c = mix(c, vec3(l), 0.68);
    c = mix(c, vec3(l * 0.5 + 0.10, 0.012, 0.008), v * 0.72);
    fragColor = vec4(c, 1.0);
}
