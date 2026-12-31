#include "rivet.wgsl"
// The column of light over a teleporter: bands of glow winding up a tube, brightest at the floor and gone by the
// top. Drawn additively, so it only ever adds light. uv.x is round the tube, uv.y up it. This is the game's first one
// (assets/shaders/gate.fs of its first commit), kept with the map it was made for.

// Its colour, and in alpha how strong it is: full for a way in, faint for a way out.
struct Material { glow: vec4<f32> };
@group(2) @binding(0) var<uniform> material: Material;

fn hash(q: vec2<f32>) -> f32 {
    let c = vec2<i32>(floor(q));
    var h = bitcast<u32>(c.x) * 374761393u + bitcast<u32>(c.y) * 668265263u;
    h = (h ^ (h >> 13u)) * 1274126177u;
    h = h ^ (h >> 16u);
    return f32(h & 0xffffffu) / 16777216.0;
}

@fragment
fn fs_main(in: RivetVaryings) -> @location(0) vec4<f32> {
    let time = rivet_time();
    let up = in.uv.y;
    // Two strands twisting upwards, and thin rings climbing through them.
    let strands = pow(0.5 + 0.5 * sin(6.2832 * (in.uv.x * 2.0 + up * 1.4) - time * 3.2), 3.0);
    let rings = pow(0.5 + 0.5 * sin(6.2832 * (up * 5.0 - time * 0.9)), 10.0);
    let flicker = 0.85 + 0.15 * hash(vec2<f32>(floor(time * 24.0), floor(up * 40.0)));
    let fade = pow(max(1.0 - up, 0.0), 1.1);
    let light = (0.3 + 1.3 * strands + 1.0 * rings) * fade * flicker * material.glow.a;
    return vec4<f32>(material.glow.rgb * light, light);
}
