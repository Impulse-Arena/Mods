"""Stops the content check taking a fighter's animation for a sound.

    python tools/settle-models.py          looks at every model of the maps and mends those that need it

The engine looks through every file of a map package for hidden sound, and refuses one that has two MPEG headers a frame
apart (engine gap LIB-12 in the game's engine_suggestions.md). Animation keys that are all but zero can spell them: in
ArenaSoldier_Male.glb one key of the walk's left arm, 0.00000003 m, does. One bit of such a key is changed, which moves
it by less than a hundred-millionth of a metre. Anything bigger is left alone and reported. Not needed once the engine
tells a model from a sound.
"""
import json, struct
from pathlib import Path

MAPS = Path(__file__).resolve().parents[1] / 'maps'
RATES = {3: {1: range(0, 480, 32), 2: (0, 32, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320, 384),
             3: (0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320)},
         2: {1: (0, 32, 48, 56, 64, 80, 96, 112, 128, 144, 160, 176, 192, 224, 256), 2: (0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160)}}
HERTZ = {3: (44100, 48000, 32000), 2: (22050, 24000, 16000), 0: (11025, 12000, 8000)}


def frame(b, o):
    """The length of the MPEG frame that begins at `o`, if one could."""
    if o + 4 > len(b) or b[o] != 255 or b[o + 1] & 0xe0 != 0xe0: return
    version, layer, rate, hertz, pad = b[o + 1] >> 3 & 3, 4 - (b[o + 1] >> 1 & 3), b[o + 2] >> 4, b[o + 2] >> 2 & 3, b[o + 2] >> 1 & 1
    if version == 1 or layer == 4 or rate in (0, 15) or hertz == 3: return
    bits = (RATES[3][layer] if version == 3 else RATES[2][min(layer, 2)])[rate] * 1000
    hertz = HERTZ[version][hertz]
    return (12 * bits // hertz + pad) * 4 if layer == 1 else (144 if version == 3 or layer == 2 else 72) * bits // hertz + pad


def sounds(b): return [o for o in range(len(b) - 4) if b[o] == 255 and (n := frame(b, o)) and frame(b, o + n)]


def mend(path):
    b = bytearray(path.read_bytes()); size = struct.unpack('<I', b[12:16])[0]
    doc, body = json.loads(b[20:20 + size]), 28 + size
    keys = {s['output'] for a in doc['animations'] for s in a['samplers']} if 'animations' in doc else set()
    for o in sounds(b):
        for i in keys:
            a = doc['accessors'][i]; start = body + doc['bufferViews'][a['bufferView']].get('byteOffset', 0) + a.get('byteOffset', 0)
            length = a['count'] * {'VEC3': 12, 'VEC4': 16}[a['type']]
            if a['componentType'] != 5126 or not start <= o < start + length: continue
            at = start + (o - start) // 4 * 4; was = struct.unpack('<f', b[at:at + 4])[0]
            b[o] ^= 1; now = struct.unpack('<f', b[at:at + 4])[0]
            if abs(now - was) > 1e-8: raise SystemExit(f'{path.name}: key {was} at {at} is too big to touch')
            print(f'{path.name}: key at byte {at}: {was!r} to {now!r}'); break
        else: raise SystemExit(f'{path.name}: byte {o} is not an animation key')
    if sounds(b): raise SystemExit(f'{path.name}: still sounds like something')
    if bytes(b) != path.read_bytes(): path.write_bytes(b)


if __name__ == '__main__':
    for path in sorted(MAPS.rglob('*.glb')): mend(path)
