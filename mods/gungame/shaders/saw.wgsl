#include "rivet.wgsl"
// The blade launcher's saw (guns/saw.obj, "shell" in weapons.json): a disc of hard light, the same light as the flags'
// banners, spinning flat as it flies. Drawn additively from both sides. Which part a face is
// comes in uv.x's whole part, its place across the part in the fraction (0 at the centre, 1 at the edge); uv.y runs
// once round the disc.
//   0  the hub: a ring and three spokes        2  the saw's band and its teeth, burning white at their points
// glow is its colour, which the game takes from blue to red as its ricochets run out; heat goes from 0 to 1 while a
// new one forms on the gun: brighter, whiter, faster.
struct Material {
    glow: vec4<f32>,
    time: f32,
    heat: f32,
};
@group(2) @binding(0) var<uniform> material: Material;

@vertex
fn vs_main(v: RivetVertex) -> RivetVaryings {
    let a = material.time * (7.0 + material.heat * 5.0) * 6.2832;
    let c = cos(a); let s = sin(a);
    let p = vec3<f32>(v.position.x * c - v.position.z * s, v.position.y, v.position.x * s + v.position.z * c);
    let n = vec3<f32>(v.normal.x * c - v.normal.z * s, v.normal.y, v.normal.x * s + v.normal.z * c);
    var o = rivet_transform(v, p, n);
    o.custom0 = vec4<f32>(v.uv, 0.0, 1.0);
    return o;
}

@fragment
fn fs_main(in: RivetVaryings) -> @location(0) vec4<f32> {
    let kind = floor(in.custom0.x * 0.5 + 0.001) * 2.0;
    let r = in.custom0.x - kind;
    let round = in.custom0.y;
    let heat = clamp(material.heat, 0.0, 1.0);
    let hot = mix(material.glow.rgb, vec3<f32>(1.0, 0.95, 0.85) * 1.5, heat * 0.6);
    var light = 0.0;
    if (kind < 1.0) {
        // The hub: a bright ring at its edge, a faint fill, and three spokes.
        let ring = smoothstep(0.75, 0.95, r);
        let spokes = pow(0.5 + 0.5 * cos(round * 6.2832 * 3.0), 24.0) * smoothstep(0.2, 0.5, r);
        light = 0.18 + ring * 1.4 + spokes * 0.9 + (1.0 - smoothstep(0.0, 0.25, r)) * 1.2;
    } else {
        // The band: brighter outward, the teeth's points white-hot, a ripple running round it.
        let ripple = 0.75 + 0.25 * sin(round * 6.2832 * 24.0 - material.time * 40.0);
        light = (0.35 + pow(r, 2.0) * 1.6) * ripple + pow(r, 8.0) * 2.5 * (1.0 + heat);
    }
    light *= (0.9 + heat * 0.8) * material.glow.a;
    let c = mix(hot, vec3<f32>(1.0, 0.97, 0.9), clamp(pow(r, 6.0) * select(0.0, 0.8, kind > 1.0), 0.0, 1.0));
    return vec4<f32>(c * light, light);
}
