#version 330
// GLSL port of JumpRift.shader, look = Violet (2). Same maths, line for line where it matters.
// Extra uniforms switch each building block on/off so every stage of the video comes from this one shader.
// uView 0: the 3D lens (as in Unity). uView 1: top-down view of the disk pattern (for explaining the gas).
out vec4 fragColor;
uniform vec2 uRes;
uniform float uTime;
uniform sampler2D uBg;
uniform vec3 uRo;
uniform float uZoom;

uniform float uView, uPattern, uOct;
uniform float uHorizon, uLens, uChroma, uRing, uDisk, uGas, uHeat, uDoppler, uJets;
uniform float uSwirl, uSpin;
uniform float uWobble, uJagged, uBands, uThreads, uArcs, uLop, uTear, uHaze;

const float PI = 3.14159265;
const float DiskRadius = 7.0, LensingStrength = 1.1, Turbulence = 0.85;
const float BandCount = 0.8, BandWidth = 0.5, BandBright = 1.5;
const float ThreadCount = 2.3, ThreadWidth = 1.0, ThreadBright = 1.1;
const float JaggedDetail = 0.8, Break = 0.85, BreakScale = 0.5, Lopsided = 0.42, RimTear = 0.7, Haze = 0.28;

vec2 Hash22(vec2 p) {
    p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
    return -1.0 + 2.0 * fract(sin(p) * 43758.5453123);
}
float Noise2D(vec2 p) {
    vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f);
    return mix(mix(dot(Hash22(i), f), dot(Hash22(i + vec2(1, 0)), f - vec2(1, 0)), u.x),
               mix(dot(Hash22(i + vec2(0, 1)), f - vec2(0, 1)), dot(Hash22(i + vec2(1, 1)), f - vec2(1, 1)), u.x), u.y);
}
float Fbm(vec2 p, float oct) {
    float v = 0.0, a = 0.5;
    for (int i = 0; i < 4; i++) {
        if (float(i) >= oct) break;
        v += a * Noise2D(p);
        p = vec2(0.8 * p.x - 0.6 * p.y, 0.6 * p.x + 0.8 * p.y) * 2.04;
        a *= 0.5;
    }
    return v;
}
float Fbm(vec2 p) { return Fbm(p, 4.0); }

// HLSL float3x3(a..i) is row-major and mul(M, v) = M/v. GLSL mat3 is column-major, so transpose on build.
mat3 DiskRotation() {
    float cz = cos(0.16), sz = sin(0.16), cx = cos(0.10), sx = sin(0.10);
    mat3 rz = transpose(mat3(cz, sz, 0, -sz, cz, 0, 0, 0, 1));
    mat3 rx = transpose(mat3(1, 0, 0, 0, cx, sx, 0, -sx, cx));
    return rz * rx;
}

// The Violet gas at a disk-space point: returns pattern pieces (for the 2D view too).
struct Gas { float broad, thread, arcs, lop, tear, n2; };
Gas GasAt(vec2 rotXZ, float rDisk) {
    Gas g;
    float n1 = Fbm(rotXZ * 1.65);
    g.n2 = Fbm(rotXZ * 3.8 + vec2(n1 * 1.4, -uTime * 0.25));
    float warped = rDisk + uWobble * 1.3 * Noise2D(rotXZ * 0.32) + uJagged * 0.5 * Noise2D(rotXZ * JaggedDetail + 21.0);
    float thicken = (BandWidth - 0.5) * 0.8;
    g.broad = smoothstep(-0.2 - thicken, 0.22 - thicken, Noise2D(vec2(warped * BandCount, 0.37)));
    g.thread = pow(clamp(1.0 - abs(Noise2D(vec2(warped * ThreadCount, 5.2))) * 6.0 / ThreadWidth, 0.0, 1.0), 2.0)
             * smoothstep(-0.12, 0.2, Noise2D(vec2(warped * 0.8, 9.1)));
    g.arcs = mix(1.3 - Break, 1.3, smoothstep(-0.28, 0.28, Noise2D(rotXZ * BreakScale + 7.0)));
    g.lop = 1.0 + Lopsided * dot(rotXZ / rDisk, vec2(0.8, 0.6));
    g.tear = Noise2D(rotXZ * 0.45 + 13.0) * RimTear;
    return g;
}

vec3 HeatColor(float heat) {
    vec3 col = mix(vec3(0.36, 0.13, 0.85), vec3(0.6, 0.44, 1.0), smoothstep(0.1, 0.7, heat));
    return mix(col, vec3(0.96, 0.93, 1.0), smoothstep(0.85, 1.3, heat));
}

vec4 SampleDisk(vec3 dPos, vec3 viewDir, float rs, mat3 diskRot, float densityScale) {
    float rDisk = length(dPos.xz);
    float innerR = rs * 1.42, outerR = DiskRadius;
    if (rDisk <= innerR || rDisk >= outerR) return vec4(0);
    float radialT = clamp((rDisk - innerR) / max(outerR - innerR, 0.05), 0.0, 1.0);
    float innerEdge = smoothstep(innerR, innerR + rs * 0.32, rDisk);
    float thickness = (0.065 + 0.14 * radialT);
    float vertNorm = dPos.y / max(thickness, 0.02);
    float vertFade = exp(-vertNorm * vertNorm * 2.4);
    if (vertFade < 0.01) return vec4(0);

    float angle = -uTime * uSpin - uSwirl / (rDisk + 0.45);
    float ca = cos(angle), sa = sin(angle);
    vec2 rotXZ = vec2(ca * dPos.x + sa * dPos.z, -sa * dPos.x + ca * dPos.z);

    vec3 tangent = diskRot * normalize(vec3(-dPos.z, 0.0, dPos.x) + vec3(1e-4, 0.0, 0.0));
    float doppler = clamp(dot(tangent, -viewDir), -1.0, 1.0);
    float beam = mix(1.0, pow(max(1.0 + doppler * 0.42, 0.25), 1.65), uDoppler);

    // plain disk (uGas = 0): even violet, radial fade only
    float outerFade = pow(max(1.0 - radialT, 0.0), 1.1);
    float wispy = 0.75, striations = 0.0;
    float heat = clamp((1.0 - radialT) * 1.15 + doppler * 0.22 * uDoppler, 0.0, 1.35);
    if (uGas > 0.0) {
        Gas g = GasAt(rotXZ, rDisk);
        heat = clamp((1.0 - radialT) * 1.15 + g.thread * 0.35 + g.broad * 0.12 + doppler * 0.22 * uDoppler, 0.0, 1.35);
        striations = g.thread;
        float gas = (Haze * uHaze + g.broad * BandBright * uBands + g.thread * ThreadBright * uThreads)
                  * mix(1.0, g.arcs, uArcs) * mix(1.0, g.lop, uLop) * (1.0 + 0.5 * g.n2);
        wispy = mix(0.75, gas, uGas);
        float tornFade = pow(max(1.0 - radialT, 0.0), 0.65) * (1.0 - smoothstep(0.5, 1.0, radialT * 0.85 + g.tear));
        outerFade = mix(pow(max(1.0 - radialT, 0.0), 0.65), tornFade, uTear);
    }
    vec3 col = mix(vec3(0.6, 0.44, 1.0), HeatColor(heat), uHeat);
    float intensity = innerEdge * outerFade * vertFade * wispy * (0.68 + 0.52 * striations) * beam;
    return vec4(col * intensity * (1.25 * densityScale + 0.15), clamp(intensity * densityScale, 0.0, 0.92));
}

vec3 Bg(vec2 uv) { return texture(uBg, clamp(uv, 0.002, 0.998)).rgb; }

// ---------------------------------------------------------------- 2D pattern view
vec3 PatternView(vec2 uv) {
    vec2 p = uv * 8.0;                     // disk units, top-down
    float rs = 0.64, r = length(p);
    vec3 ink = vec3(0.93, 0.92, 0.96), vio = vec3(0.6, 0.44, 1.0), bg = vec3(0.043, 0.039, 0.063);
    float angle = -uTime * uSpin - uSwirl / (r + 0.45);
    vec2 q = vec2(cos(angle) * p.x + sin(angle) * p.y, -sin(angle) * p.x + cos(angle) * p.y);
    int P = int(uPattern + 0.5);
    if (P == 0) return mix(bg, ink, 0.5 + 0.5 * Noise2D(p * 0.8));                    // gradient noise
    if (P == 1) return mix(bg, ink, clamp(0.5 + Fbm(p * 0.6, uOct), 0.0, 1.0));       // fbm, uOct octaves
    if (P == 7) {                                                                      // polar grid, twisted by swirl
        float a = atan(q.y, q.x) / (2.0 * PI) + 0.5;
        float spokes = 1.0 - smoothstep(0.0, 0.05, abs(fract(a * 16.0) - 0.5) * 2.0 - 0.9 + 0.9);
        float lines = smoothstep(0.92, 0.97, abs(fract(a * 16.0) - 0.5) * 2.0);
        float rings = smoothstep(0.9, 0.96, abs(fract(r * 1.2) - 0.5) * 2.0);
        float m = max(lines, rings) * step(rs * 1.42, r) * step(r, DiskRadius);
        return mix(bg, ink, m * 0.85);
    }
    if (r < rs * 1.42 || r > DiskRadius) return bg;
    Gas g = GasAt(q, r);
    if (P == 2) {                                                                      // warped radius contours
        float w = r + uWobble * 1.3 * Noise2D(q * 0.32) + uJagged * 0.5 * Noise2D(q * JaggedDetail + 21.0);
        float line = smoothstep(0.9, 0.97, abs(fract(w * 0.9) - 0.5) * 2.0);
        return mix(bg, ink, line);
    }
    float t = clamp((r - rs * 1.42) / (DiskRadius - rs * 1.42), 0.0, 1.0);
    if (P == 3) return mix(bg, ink, g.broad * 0.85 * pow(1.0 - t, 0.65));
    if (P == 4) return mix(bg, vio * 1.4, g.thread * pow(1.0 - t, 0.4));
    float gas = (Haze * uHaze + g.broad * BandBright * uBands + g.thread * ThreadBright * uThreads)
              * mix(1.0, g.arcs, uArcs) * mix(1.0, g.lop, uLop);
    float fade = mix(pow(1.0 - t, 0.65), pow(1.0 - t, 0.65) * (1.0 - smoothstep(0.5, 1.0, t * 0.85 + g.tear)), uTear);
    float v = clamp(gas * fade * 0.6, 0.0, 1.2);
    vec3 col = mix(ink, HeatColor((1.0 - t) * 1.15 + g.thread * 0.35 + g.broad * 0.12), uHeat);
    return mix(bg, col, clamp(v, 0.0, 1.0));
}

// ---------------------------------------------------------------- 3D lens view
void main() {
    vec2 screenUV = gl_FragCoord.xy / uRes;
    vec2 uv = (gl_FragCoord.xy - 0.5 * uRes) / (0.5 * uRes.y);    // y in [-1,1]
    if (uView > 0.5) { fragColor = vec4(PatternView(uv * uZoom), 1.0); return; }

    vec2 quadP = uv * uZoom;
    float quadLength = length(quadP);
    float quadFade = smoothstep(0.99, 0.72, quadLength);
    vec3 straight = Bg(screenUV);
    if (quadFade <= 0.001) { fragColor = vec4(straight, 1.0); return; }

    vec3 ro = uRo;
    vec3 fwd = normalize(-ro);
    vec3 right = normalize(cross(fwd, vec3(0, 1, 0)));
    vec3 up = cross(right, fwd);
    vec3 P = (right * quadP.x + up * quadP.y) * (24.0 / 2.05);
    vec3 rdInit = normalize(P - ro);

    float b = dot(ro, rdInit);
    float bound = DiskRadius + 1.85;
    float disc = b * b - (dot(ro, ro) - bound * bound);
    if (disc < 0.0 || sqrt(disc) - b < 0.0) { fragColor = vec4(straight, 1.0); return; }
    float sqrtDisc = sqrt(disc);

    float rs = 0.64;
    mat3 diskRot = DiskRotation();
    mat3 diskInv = transpose(diskRot);
    vec3 pos = ro + rdInit * max(0.0, -b - sqrtDisc);
    vec3 dir = rdInit;
    vec3 prevDPos = diskInv * pos;
    vec3 light = vec3(0);
    float transmittance = 1.0, photonGlow = 0.0;
    bool hitHorizon = false;

    for (int i = 0; i < 112; i++) {
        float r2 = dot(pos, pos), r = sqrt(r2);
        if (uHorizon > 0.5 && r < rs * 1.02) { hitHorizon = true; break; }
        if (r > bound + 0.15 && dot(pos, dir) > 0.0) break;

        float photonDist = abs(r - rs * 1.48) / rs;
        photonGlow += exp(-photonDist * 18.0) * 0.085 * transmittance;

        float stepLen = clamp(0.11 * max(r - rs * 0.72, 0.08), 0.03, 0.34);
        vec3 h = cross(pos, dir);
        vec3 accel = -1.5 * rs * LensingStrength * uLens * dot(h, h) * pos / (r2 * r2 * r + 1e-4);

        if (uJets > 0.0) {
            vec3 axis = diskInv * pos;
            float upd = abs(axis.y);
            float jet = exp(-dot(axis.xz, axis.xz) * 9.0 / (0.35 + upd * 0.2)) * smoothstep(rs * 1.3, rs * 3.0, upd)
                      * exp(-upd * 0.2) * smoothstep(bound, bound * 0.5, upd) * smoothstep(uJets * bound + 0.5, uJets * bound - 0.5, upd);
            light += transmittance * vec3(0.68, 0.55, 1.0) * jet * stepLen * 2.2;
        }

        vec3 nextDir = normalize(dir + accel * stepLen);
        vec3 nextPos = pos + 0.5 * (dir + nextDir) * stepLen;
        vec3 dPos = diskInv * pos;

        if (uDisk > 0.0) {
            if (prevDPos.y * dPos.y <= 0.0 && i > 0) {
                vec3 crossing = mix(prevDPos, dPos, abs(prevDPos.y) / (abs(prevDPos.y) + abs(dPos.y) + 1e-4));
                crossing.y = 0.0;
                vec4 hit = SampleDisk(crossing, dir, rs, diskRot, 0.72) * uDisk;
                light += transmittance * hit.rgb;
                transmittance *= 1.0 - hit.a * 0.65;
            }
            vec4 slab = SampleDisk(dPos, dir, rs, diskRot, 0.26) * uDisk;
            if (slab.a > 0.002) { light += transmittance * slab.rgb; transmittance *= 1.0 - slab.a; }
        }
        if (transmittance < 0.015) break;
        prevDPos = dPos; pos = nextPos; dir = nextDir;
    }

    vec3 background = vec3(0);
    float lensMag = 0.0;
    if (!hitHorizon) {
        vec3 defl = dir - rdInit;
        lensMag = length(defl);
        vec2 offset = vec2(dot(defl, right), dot(defl, up)) * (0.36 * LensingStrength);
        vec2 chroma = normalize(offset + vec2(1e-4, 0.0)) * uChroma * clamp(lensMag * 1.4, 0.0, 1.5);
        vec2 suv = screenUV - offset;
        background = vec3(Bg(suv + chroma).r, Bg(suv).g, Bg(suv - chroma).b);
    }
    photonGlow *= uRing;
    vec3 col = background * transmittance + light + vec3(0.82, 0.75, 1.0) * photonGlow;
    float alpha = max(max(hitHorizon ? 1.0 : 0.0, 1.0 - transmittance),
                      max(clamp(lensMag * 1.65 * LensingStrength, 0.0, 1.0), clamp(photonGlow * 1.4, 0.0, 1.0)));
    alpha = clamp(alpha, 0.0, 1.0) * quadFade;
    fragColor = vec4(mix(straight, clamp(col, 0.0, 1.0), alpha), 1.0);
}
