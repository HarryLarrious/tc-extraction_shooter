#version 330
#extension GL_ARB_separate_shader_objects : require

uniform sampler2D InSampler;

layout(std140) uniform SamplerInfo {
    vec2 OutSize;
    vec2 InSize;
};

// Aiming: the middle of the picture, magnified, with a little of the lost edge
// won back. Past 2x it is a scope: a dark tube with a fine cross.
layout(std140) uniform ZoomConfig {
    float Zoom;
};

layout(location = 0) in vec2 texCoord;
layout(location = 0) out vec4 fragColor;

void main() {
    vec2 at = (texCoord - 0.5) / Zoom + 0.5;
    vec2 px = 0.75 / InSize;
    vec3 c = texture(InSampler, at).rgb;
    vec3 around = (texture(InSampler, at + vec2(px.x, 0.0)).rgb + texture(InSampler, at - vec2(px.x, 0.0)).rgb + texture(InSampler, at + vec2(0.0, px.y)).rgb + texture(InSampler, at - vec2(0.0, px.y)).rgb) * 0.25;
    c += (c - around) * min(1.2, Zoom - 1.0);
    vec2 p = (texCoord - 0.5) * vec2(InSize.x / InSize.y, 1.0);
    float r = length(p);
    if (Zoom > 2.0) {
        float line = 1.2 / InSize.y;
        float thick = r > 0.17 ? 2.6 : 0.8;
        if ((abs(p.x) < line * thick || abs(p.y) < line * thick) && r > 0.012 && r < 0.44) {
            c = mix(c, vec3(0.03), 0.85);
        }
        if (r < 0.0035) {
            c = vec3(1.0, 0.16, 0.08);
        }
        c *= 1.0 - smoothstep(0.36, 0.44, r) * 0.9;
        c = mix(c, vec3(0.012), smoothstep(0.437, 0.443, r));
    } else {
        c *= 1.0 - smoothstep(0.30, 0.95, r) * 0.55;
    }
    fragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}
