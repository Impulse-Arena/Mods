# Builds the Gun Game mod's saw blade sounds (mods/gungame/sfx):
#   gun_blade_0-1       the throw: a bright steel "shing" as the saw leaves the emitter, a punch under it, a hum of hard
#                       light, and the saw's whirr going away
#   blade_ricochet_0-2  a ricochet: a bell-bright clang of steel on the wall, a crackle of sparks, and the whirr winding
#                       up again faster (it comes off a quarter faster). library.json plays them as three cues, each
#                       pitched a step higher, one for each ricochet in turn (the last a warning)
#   blade_break_0       the saw breaking up on its last wall: a shatter of glass and light, sparks, the whirr dying
#
#   python -I mods/gungame/tools/synth-blade-sfx.py mods/gungame/sfx <scratch folder> <Kenney Impact Sounds "Audio" folder> <Kenney Sci-fi Sounds "Audio" folder>
#
# Recorded layers from Kenney's Impact Sounds 1.0 and Sci-fi Sounds 1.0 (both CC0 1.0; sources and checksums in
# mods/gungame/sfx/NOTICE.md), under layers synthesised here and released CC0. Seeded, so a rebuild writes the
# same files. Requires ffmpeg on PATH.
import math, random, struct, subprocess, sys, wave
from pathlib import Path

RATE = 44100
out, scratch, impact, scifi = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
out.mkdir(parents=True, exist_ok=True); scratch.mkdir(parents=True, exist_ok=True)

def blank(s): return [0.0] * int(s * RATE)
def add(buf, layer, at=0.0, gain=1.0):
    o = int(at * RATE)
    for i, v in enumerate(layer):
        if o + i < len(buf): buf[o + i] += v * gain
def norm(x, peak=1.0):
    m = max(1e-9, max(abs(v) for v in x)); return [v * peak / m for v in x]
def fade(x, seconds):
    n = min(len(x), int(seconds * RATE))
    for i in range(n): x[len(x) - n + i] *= (1 - i / n) ** 2
    return x
def ring(partials, seconds, rng, decay=6):
    # Inharmonic partials ringing out: struck steel.
    o = blank(seconds)
    for k, f in enumerate(partials):
        ph = rng.uniform(0, 6.28); a = 1 / (1 + k * .5)
        for i in range(len(o)): o[i] += math.sin(ph + 2 * math.pi * f * i / RATE) * a * math.exp(-i / RATE * (decay + k * 3))
    return norm(o)
def whirr(f0, f1, seconds, rise=3.0, attack=.004):
    # A saw spinning: a tone with its teeth's buzz on it (sixteen teeth) gliding from f0 towards f1, fading out.
    o = []; ph = 0.0; n = int(seconds * RATE)
    for i in range(n):
        t = i / n; f = f1 + (f0 - f1) * math.exp(-t * rise); ph += 2 * math.pi * f / RATE
        teeth = .5 + .5 * math.sin(ph * 16)
        o.append((math.sin(ph) * .55 + math.sin(ph * 2.01) * .25 + (teeth - .5) * .5 * math.sin(ph * 3)) * (1 - t) ** 1.6 * min(1, i / (attack * RATE)))
    return norm(o)
def shing(seconds, f0, f1, rng):
    # A blade drawn fast: noise through a resonance sweeping up, sharp at the start.
    o = []; y1 = y2 = 0.0; n = int(seconds * RATE)
    for i in range(n):
        t = i / n; f = f0 * (f1 / f0) ** t; r = .985
        w = 2 * math.pi * f / RATE; x = rng.uniform(-1, 1)
        y = x * (1 - r) * 4 + 2 * r * math.cos(w) * y1 - r * r * y2; y2, y1 = y1, y
        o.append(y * (1 - t) ** 2 * min(1, i / 60))
    return norm(o)
def thump(f, seconds):
    return norm([math.sin(2 * math.pi * f * (i / RATE) * (1 - .35 * i / (seconds * RATE))) * math.exp(-i / RATE * 28) * min(1, i / 40) for i in range(int(seconds * RATE))])
def sparks(seconds, rng, count):
    # A crackle: short bright clicks scattered over the first part, thinning out.
    o = blank(seconds)
    for _ in range(count):
        at = int((rng.random() ** 2) * seconds * .8 * RATE); g = rng.uniform(.3, 1)
        for k in range(int(.0025 * RATE)):
            if at + k < len(o): o[at + k] += rng.uniform(-1, 1) * g * math.exp(-k / 18)
    return norm(o)
def rec(path, pitch):
    tmp = scratch / 'rec.wav'
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(path), '-af', f'asetrate={int(44100 * pitch)},aresample={RATE}',
                    '-ac', '1', '-c:a', 'pcm_s16le', str(tmp)], check=True)
    with wave.open(str(tmp)) as w:
        n = w.getnframes(); d = struct.unpack(f'<{n}h', w.readframes(n))
    return norm([v / 32768 for v in d])
def write(name, buf, room=True):
    buf = norm(buf, .95); wav = scratch / f'{name}.wav'
    with wave.open(str(wav), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1, min(1, v)) * 32767)) for v in buf))
    chain = ('aecho=0.85:0.5:23|47|71:0.22|0.14|0.08,' if room else '') + 'highpass=f=45,acompressor=threshold=-14dB:ratio=4:attack=1:release=60:makeup=2,alimiter=limit=0.95:level=false'
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(wav), '-af', chain,
                    '-ac', '1', '-ar', str(RATE), '-c:a', 'libvorbis', '-q:a', '6', str(out / f'{name}.ogg')], check=True)
    print(name)

# The throw.
for v in range(2):
    rng = random.Random(5100 + v); j = 1 + .05 * (v - .5)
    b = blank(.75)
    add(b, shing(.12, 2600 * j, 9500 * j, rng), 0, .8)
    add(b, thump(68 * j, .25), 0, .9)
    add(b, rec(scifi / f'forceField_00{v}.ogg', 1.6 * j), .0, .45)
    add(b, ring([3100 * j, 4650 * j, 6900 * j], .35, rng, decay=10), .004, .3)
    add(b, fade(whirr(1400 * j, 820 * j, .7, rise=2.0, attack=.02), .25), .02, .55)
    write(f'gun_blade_{v}', b)

# A ricochet.
for v in range(3):
    rng = random.Random(4100 + v); j = 1 + .05 * (v - 1)
    b = blank(.7)
    add(b, rec(impact / f'impactBell_heavy_00{v}.ogg', 1.35 * j), 0, .75)
    add(b, rec(impact / f'impactMetal_heavy_00{v}.ogg', 1.2 * j), 0, .7)
    add(b, sparks(.3, rng, 26), .002, .45)
    add(b, ring([2350 * j, 3870 * j, 5230 * j, 7400 * j], .6, rng), .003, .35)
    # Off the wall it winds up again, faster: the whirr climbing as it goes.
    add(b, fade(whirr(900 * j, 1900 * j, .55, rise=4.0, attack=.03), .3), .03, .5)
    write(f'blade_ricochet_{v}', b)

# The break-up.
rng = random.Random(6100)
b = blank(1.1)
add(b, rec(impact / 'impactGlass_heavy_000.ogg', 1.1), 0, .8)
add(b, rec(impact / 'impactBell_heavy_003.ogg', .9), 0, .6)
add(b, thump(80, .3), 0, .6)
add(b, sparks(.6, rng, 60), .004, .5)
add(b, shing(.3, 9000, 1800, rng), .01, .35)
add(b, fade(whirr(1600, 300, 1.0, rise=1.5), .5), .02, .4)
write('blade_break_0', b)
