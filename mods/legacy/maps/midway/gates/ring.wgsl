#include "rivet.wgsl"
// A teleporter's rings, as the game's first commit moved them (ArenaGateMarks.cs). A way in: three rise up the column and
// close in, quickening, bright at the floor and gone by the top. A way out: two spread across the floor.
// uv.x is which ring of how many, uv.y how far out on it a point is.

// Its colour, and in alpha which it is: 1 a way in, 0 a way out.
struct Material { glow: vec4<f32> };
@group(2) @binding(0) var<uniform> material: Material;

const WIDE: f32 = 0.8;
const TALL: f32 = 2.7;

fn phase_of(which: f32) -> f32 {
    let entry = material.glow.a > 0.5;
    let count = select(2.0, 3.0, entry);
    return fract(rivet_time() * select(0.4, 0.55, entry) + floor(which * count) / count);
}

@vertex
fn vs_main(v: RivetVertex) -> RivetVaryings {
    let phase = phase_of(v.uv.x);
    let climb = phase * phase;
    var radius = 0.2 + 1.05 * phase;
    var height = 0.07 + 0.004 * floor(v.uv.x * 2.0);
    if (material.glow.a > 0.5) {
        radius = WIDE * (1.05 - 0.6 * climb);
        height = 0.12 + TALL * 0.92 * climb;
    }
    let way = normalize(v.position.xz) * radius * v.uv.y;
    return rivet_transform(v, vec3<f32>(way.x, height, way.y), v.normal);
}

@fragment
fn fs_main(in: RivetVaryings) -> @location(0) vec4<f32> {
    let phase = phase_of(in.uv.x);
    var light = min(phase * 5.0, 1.0) * (1.0 - phase) * 0.7;
    if (material.glow.a > 0.5) { light = min(phase * 6.0, 1.0) * (1.0 - phase * phase) * 1.6; }
    return vec4<f32>(material.glow.rgb * light, light);
}
