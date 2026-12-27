#include "rivet.wgsl"
// A ball of energy in flight: the plasma gun's and the BFG's ("shell" in assets/weapons.json). Drawn additively on a
// smooth ball: white-hot in the middle, its own colour round that, and no hard edge. A ripple crawls over it.
struct Material {
    glow: vec4<f32>,
    time: f32,
    heat: f32,
};
@group(2) @binding(0) var<uniform> material: Material;

@vertex
fn vs_main(v: RivetVertex) -> RivetVaryings {
    var o = rivet_transform(v, v.position, v.normal);
    o.custom0 = vec4<f32>(v.position, 1.0);
    return o;
}

@fragment
fn fs_main(in: RivetVaryings) -> @location(0) vec4<f32> {
    // 1 where the ball faces the camera, 0 at its edge. Only its near side is lit, so it is not drawn twice over.
    let facing = max(dot(normalize(in.normal), normalize(rivet_camera_position() - in.world)), 0.0);
    let p = in.custom0.xyz * 7.0;
    let t = material.time * 9.0;
    let ripple = 0.8 + 0.2 * sin(p.x + t) * sin(p.y - t * 0.8) * sin(p.z + t * 1.2);
    let body = pow(facing, 1.6) * ripple;
    let core = pow(facing, 7.0);
    let c = material.glow.rgb * body * 1.3 + vec3<f32>(core);
    return vec4<f32>(c * material.glow.a, body * material.glow.a);
}
