#version 330
#extension GL_ARB_separate_shader_objects : require

#ifdef GLINT
#include <minecraft:globals.glsl>
#endif
#include <minecraft:fog.glsl>
#include <minecraft:dynamictransforms.glsl>
#include <minecraft:oit.glsl>

uniform sampler2D Sampler0;

#ifdef DISSOLVE
uniform sampler2D DissolveMaskSampler;
#endif

#ifdef GLINT
uniform sampler2D GlintSampler;
#endif

layout(location = 0) in float sphericalVertexDistance;
layout(location = 1) in float cylindricalVertexDistance;
#ifdef PER_FACE_LIGHTING
layout(location = 2) in vec4 vertexPerFaceColorBack;
layout(location = 3) in vec4 vertexPerFaceColorFront;
#else
layout(location = 2) in vec4 vertexColor;
#endif

#ifndef EMISSIVE
layout(location = 4) in vec4 lightMapColor;
#endif

#ifndef NO_OVERLAY
layout(location = 5) in vec4 overlayColor;
#endif

layout(location = 6) in vec2 texCoord0;
#ifdef GLINT
layout(location = 7) in vec2 texCoordGlint;
#endif

#ifndef OIT_ALPHA_ONLY
layout(location = 0) out vec4 fragColor;
#endif

// Arms: see entity.vsh. armNet is the place on the head's net, in pixels of the skin.
layout(location = 8) in vec2 armNet;
layout(location = 9) flat in int isArm;

// From the net of the 8 x 8 x 8 head (x 0..32, y 0..16; the hat layer from x 32)
// to an arm's: w x 12 x 4, base layer and sleeve. The left arm is a mirrored box,
// so it shows its back faces, and its net has to be read the other way round.
vec2 arm_uv(vec2 net) {
    bool left = !gl_FrontFacing;
    bool sleeve = net.x >= 32.0;
    float x = sleeve ? net.x - 32.0 : net.x;
    float y = net.y;
    float w = texelFetch(Sampler0, ivec2(54, 20), 0).a < 0.5 ? 3.0 : 4.0;      // slim skins leave this pixel empty
    if (left) {
        x = y < 8.0 ? (x < 16.0 ? 24.0 - x : 40.0 - x) : (x < 24.0 ? 24.0 - x : 56.0 - x);
    }
    vec2 t;
    if (y < 8.0) {
        t = vec2(x < 16.0 ? 4.0 + (x - 8.0) / 8.0 * w : 4.0 + w + (x - 16.0) / 8.0 * w, y * 0.5);
    } else {
        t.y = 4.0 + (y - 8.0) * 1.5;
        t.x = x < 8.0 ? x * 0.5 : x < 16.0 ? 4.0 + (x - 8.0) / 8.0 * w : x < 24.0 ? 4.0 + w + (x - 16.0) * 0.5 : 8.0 + w + (x - 24.0) / 8.0 * w;
    }
    vec2 base = left ? (sleeve ? vec2(48.0, 48.0) : vec2(32.0, 48.0)) : (sleeve ? vec2(40.0, 32.0) : vec2(40.0, 16.0));
    return (base + t) / 64.0;
}

vec4 calculateFinalColor(vec4 color) {
    #ifndef NO_OVERLAY
    color.rgb = mix(overlayColor.rgb, color.rgb, overlayColor.a);
    #endif

    #ifndef EMISSIVE
    color *= lightMapColor;
    #endif

    #ifdef GLINT
    vec4 glintColor = GlintAlpha * texture(GlintSampler, texCoordGlint);
    // Matches BlendFuntion.GLINT
    color.rgb += glintColor.rgb * glintColor.rgb;
    #endif

    #ifdef OIT_ACCUMULATE
    color = sampleColorForAccumulation(color);
    vec4 fogColor = vec4(FogColor.rgb * color.a, FogColor.a);
    #else
    vec4 fogColor = FogColor;
    #endif

    return apply_fog(color, sphericalVertexDistance, cylindricalVertexDistance, FogEnvironmentalStart, FogEnvironmentalEnd, FogRenderDistanceStart, FogRenderDistanceEnd, fogColor);
}

void main() {
    vec4 color = texture(Sampler0, isArm == 1 ? arm_uv(armNet) : texCoord0);

    #ifdef OIT_ADDITIVE
    color.a = min(0.99, color.a);
    #endif

    #ifdef ALPHA_CUTOUT
    if (color.a < ALPHA_CUTOUT) {
        discard;
    }
    #endif

    #ifdef PER_FACE_LIGHTING
    vec4 faceVertexColor = gl_FrontFacing ? vertexPerFaceColorFront : vertexPerFaceColorBack;
    #else
    vec4 faceVertexColor = vertexColor;
    #endif

    #ifdef DISSOLVE
    if (faceVertexColor.a < texture(DissolveMaskSampler, texCoord0).a) {
        discard;
    }
    // The dissolve effect entirely replaces translucency
    faceVertexColor.a = 1.0;
    #endif

    color *= faceVertexColor * ColorModulator;

    #ifdef GLINT
    color.a = max(color.a, GlintAlpha);
    #endif

    #ifdef OIT_ALPHA_ONLY
    executeAlphaOnlyPhase(gl_FragCoord.z, color.a);
    #else
    fragColor = calculateFinalColor(color);
    #endif
}
