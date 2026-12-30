#include "rivet.wgsl"
// Daylight over the Pumphouse, seen through its roof light: a clear sky paling towards the horizon, a low sun and
// slow-drifting broken cloud. Wholly procedural, so it needs no texture. Game-owned shader; the sky box is centred on the camera.

// An integer hash of the lattice point: the same corner gives the same value from every cell around it, at any
// distance. (The fract-of-a-large-product hash it replaces lost precision far from the origin, and the noise built
// on it broke into hard-edged cells, most visibly in the clouds.)
fn hash(q: vec2<f32>) -> f32 {
    let c = vec2<i32>(floor(q));
    var h = bitcast<u32>(c.x) * 374761393u + bitcast<u32>(c.y) * 668265263u;
    h = (h ^ (h >> 13u)) * 1274126177u;
    h = h ^ (h >> 16u);
    return f32(h & 0xffffffu) / 16777216.0;
}

fn noise(p: vec2<f32>) -> f32 {
    let i = floor(p);
    var f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2<f32>(1.0, 0.0)), f.x), mix(hash(i + vec2<f32>(0.0, 1.0)), hash(i + vec2<f32>(1.0, 1.0)), f.x), f.y);
}

fn cloud(q: vec2<f32>) -> f32 {
    var p = q;
    var sum = 0.0;
    var weight = 0.5;
    for (var i = 0; i < 5; i++) { sum += noise(p) * weight; p = p * 2.03 + 7.1; weight *= 0.5; }
    return sum;
}

@fragment
fn fs_main(in: RivetVaryings) -> @location(0) vec4<f32> {
    let dir = normalize(in.world - rivet_camera_position());
    let up = clamp(dir.y, 0.0, 1.0);
    var colour = mix(vec3<f32>(0.74, 0.83, 0.9), vec3<f32>(0.2, 0.42, 0.72), pow(up, 0.55));
    // Below the horizon there is only haze: nothing in this map looks down at the sky.
    colour = mix(colour, vec3<f32>(0.6, 0.64, 0.66), smoothstep(0.0, -0.25, dir.y));

    let sun = normalize(vec3<f32>(0.17, 0.93, 0.33));
    let toSun = max(dot(dir, sun), 0.0);
    colour += vec3<f32>(1.0, 0.86, 0.6) * (pow(toSun, 900.0) * 6.0 + pow(toSun, 24.0) * 0.22);

    // A flat cloud deck well overhead, thinning out towards the horizon.
    if dir.y > 0.02 {
        let at = dir.xz / (dir.y + 0.12) * 1.6;
        let cover = smoothstep(0.46, 0.74, cloud(at));
        let lit = 0.82 + 0.18 * cloud(at * 2.3 + 3.0);
        colour = mix(colour, vec3<f32>(1.0, 0.98, 0.95) * lit, cover * smoothstep(0.02, 0.3, dir.y) * 0.9);
    }
    return vec4<f32>(colour, 1.0);
}
