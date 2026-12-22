#version 330
#extension GL_ARB_separate_shader_objects : require

uniform sampler2D InSampler;

layout(std140) uniform SamplerInfo {
    vec2 OutSize;
    vec2 InSize;
};

// The film stock everything is shot on. Mood picks the light: x pushes the
// highlights warm, y is how far colour is drained, z is the vignette, w is
// how much bright things bleed.
layout(std140) uniform GradeConfig {
    vec4 Mood;
};

layout(location = 0) in vec2 texCoord;
layout(location = 0) out vec4 fragColor;

float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

float grain(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453) - 0.5; }

vec3 bright(vec2 at) {
    vec3 c = texture(InSampler, at).rgb;
    return c * smoothstep(0.72, 1.0, luma(c));
}

void main() {
    vec2 px = 1.0 / InSize;
    vec2 mid = texCoord - 0.5;
    vec3 c = texture(InSampler, texCoord).rgb;

    // light bleeding off sky, muzzle and eyes: twelve taps on two rings
    vec3 halo = vec3(0.0);
    for (int i = 0; i < 6; i++) {
        float a = float(i) * 1.0472;
        vec2 d = vec2(cos(a), sin(a));
        halo += bright(texCoord + d * px * 5.0) * 0.6 + bright(texCoord + d.yx * px * 13.0) * 0.4;
    }
    c += halo / 6.0 * Mood.w;

    // cool shadows, warm highlights, then a gentle shoulder and toe
    float l = luma(c);
    c = mix(vec3(l), c, 1.0 - Mood.y);
    c += mix(vec3(-0.010, 0.002, 0.018), vec3(0.030, 0.012, -0.024) * Mood.x, smoothstep(0.08, 0.82, l));
    c = c * (2.51 * c + 0.03) / (c * (2.43 * c + 0.59) + 0.14) * 0.56 + c * 0.44;

    float v = dot(mid * vec2(1.0, 0.86), mid * vec2(1.0, 0.86));
    c *= 1.0 - Mood.z * smoothstep(0.08, 0.52, v);
    c += grain(gl_FragCoord.xy + floor(l * 97.0)) * 0.016;
    fragColor = vec4(clamp(c, 0.0, 1.0), 1.0);
}
