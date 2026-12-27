# Gun Game mod: guns

The machinegun (blaster-o), its barrel, body, lower detail meshes and texture maps were built with tools/build-guns.py and tools/bake-guns.py from Kenney’s Blaster Kit design (CC0).

`blaster-c`, `-d`, `-e`, `-g`, `-k`, `-l`, `-n`, `-p` and `-q` (the pistol, rifle, sniper rifle, plasma gun, BFG, nail gun,
lightning gun, shotgun and grenade launcher) are original models made for Impulse Arena the same way, CC0, each taking the kit
gun of the same name as its concept. They were the game's own until 28 December 2026.

`grenade-b`, the grenade launcher's shell, and `colormap.png` are from Kenney's Blaster Kit 2.1 (CC0 1.0,
https://kenney.nl/assets/blaster-kit, downloaded 27 November 2026, SHA-256
`91e3093e95427d59625e7e2ce2d0399b861600160fd0b4ada7714796b67cea8c`), recoloured by the game's `tools/detail-blasters.py`.

`blaster-s` (the blade launcher), with its `_lod1`, `_lod2` and `_dark` levels and its `_color`, `_color_lo`, `_mr` and `_glow` maps:
made for Impulse Arena by `tools/build-guns.py` (gun "blade") and baked by `tools/bake-guns.py`. CC0, like the game's other guns.
The saw it fires and holds is not part of the model. It is `saw.obj` here, lit and spun by `../shaders/saw.wgsl` as
"shell" in `../weapons.json` says. Both were made for Impulse Arena, CC0.

`variation-a.png` and `blasters_dark.mtl` are copies of the game's own (`assets/guns`), from Kenney's Blaster Kit (CC0). The
`_dark` level, used for a gun lying on the floor, needs them beside it.

To rebuild:

    python -I tools/build-guns.py artifacts/blaster-kit/built blade
    artifacts\asset-import\blender\blender-4.2.3-windows-x64\blender.exe -b -P tools\bake-guns.py -- <full path of artifacts\blaster-kit\built> <full path of this folder> blaster-s

Run these in the game's folder. The bake copies every built gun's bounds into `blasters.json`: keep only this folder's guns.
