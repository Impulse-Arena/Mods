# Gun Game mod: sound sources

The blade launcher's sounds are all built by `tools/synth-blade-sfx.py` with ffmpeg:

- `gun_blade_0–1`: the throw
- `blade_ricochet_0–2`: a ricochet, played as three cues a step higher each
- `blade_break_0`: the saw breaking up on its last wall

The script layers recordings from two Kenney packs under sounds it synthesises: the shing, the punch, the ringing teeth, the
crackle of sparks and the saw's whirr. The synthesised layers were made for the game and are released CC0.

**Impact Sounds 1.0** (impactBell_heavy_000–003, impactMetal_heavy_000–002, impactGlass_heavy_000), by Kenney
- Licence: CC0 1.0
- Source: https://kenney.nl/assets/impact-sounds, downloaded 28 November 2026
- Archive SHA-256: 029D734AF1582474EDF3A694D1B0CEBC97C1C152F2F39FA34D4C2BAFC5DE77F8

**Sci-Fi Sounds 1.0** (forceField_000–001), by Kenney
- Licence: CC0 1.0
- Source: https://opengameart.org/content/sci-fi-sounds
- Archive SHA-256: 119340F351A5098AD814F78719438C0DA355A9CE8A4C8A3AF6A8D48AA3D49E04

Both archives are kept with their License.txt under artifacts/asset-import/sfx and are already credited by the game
(assets/sfx/NOTICE.md). Attribution is not required by the licence and is given voluntarily.

## The other guns' shots

The remaining `gun_*.ogg` files are built by the game's `tools/synth-gun-sfx.py` from the CC0 recordings below, downloaded 29
November 2026 and kept under its artifacts/asset-import/sfx. The bullet guns are the recorded shots cut to one shot with a
little low end added; the shotgun lays two blasts over a third and breaks open after; the nail gun, grenade launcher, plasma
gun and BFG add synthesised layers made for the game and released CC0. The freesound.org sounds are taken from each sound's
public high-quality preview; the licence is the sound's, whatever file it is taken from.

| Source | Author | Licence | Used for | SHA-256 of the file used |
| --- | --- | --- | --- | --- |
| [The Free Firearm Sound Library](https://opengameart.org/content/the-free-firearm-sound-library), Prepared SFX Library.7z | Ben Jaszczak, Brian Nelson, Kevin Heras, Matthew Nanney | CC0 1.0 | pistol (1911, Walther PPQ), sniper (Mosin Nagant), grenade launcher (Charles Daly pump), plasma (Ruger .22s) | archive CC1AB5A99A0A365105C7C5DD783F4B0B1FE90938114D3CEEC53856BFE005F7D6 |
| [20 gauge shotgun gunshot](https://freesound.org/people/michorvath/sounds/427595/) | michorvath | CC0 1.0 | shotgun | 97A8F4893B910E3F43F3CCFCC5EA872AF1DA917937346F14B4114A74F1974C46 |
| [Shotgun Shot](https://freesound.org/people/LeMudCrab/sounds/163455/) | LeMudCrab | CC0 1.0 | shotgun | 923025CC871C2225E1FF916471500BC05D023634C62384CCE0033CA3ED0C6D16 |
| [Mossberg 500A - 1 shot and pump](https://freesound.org/people/AnthonyChan0/sounds/159710/) | AnthonyChan0 | CC0 1.0 | shotgun, BFG | 4CC400FFC630FF90448622AB7A12D1A4AD351E5C7F6567639DA165312A26C66D |
| [Gunshot 4](https://freesound.org/people/ShawnyBoy/sounds/166191/) | ShawnyBoy | CC0 1.0 | sniper rifle | 5BA94BFC1EC09A7BEA726022ACF830C777389182CEC1BBD5AE4CCE689DEC2B36 |
| [M4 Assault rifle firing](https://freesound.org/people/mnslugger20/sounds/259758/) | mnslugger20 | CC0 1.0 | rifle | 0348A615ADE23B322D1B98214CF36098F291463E32E771E7C9D4FB4101E4CFB7 |
| [air_nailer_single_shot_1](https://freesound.org/people/reg7783/sounds/131304/) | reg7783 | CC0 1.0 | nail gun | 57BD7A52AF8EC6E0B9FC5068CAF1FB6D32DE37F26860A39B9A8E68D1EBBECD64 |
| [nailgun](https://freesound.org/people/sheepguard/sounds/583574/) | sheepguard | CC0 1.0 | nail gun | 4F7A9BBD15467A8876E1BAFB02F3A0F8CA97CC62D629FF8ECF7F29C32F3A0B42 |
| [Nail_Gun](https://freesound.org/people/tec_studio/sounds/362329/) | tec_studio | CC0 1.0 | nail gun | BCE9A2481D025B6EB75B95D323731781ABEA401A7C3BF9C9AF16D9FD98E34A0F |
| [Big Tesla coil sound cut](https://freesound.org/people/follytowers/sounds/362975/) | follytowers | CC0 1.0 | lightning gun, BFG | C60718484CC634A7270A0845D1A3D752F8B2FF07687168083CAC3DCB748639DB |
| [Electric zap](https://freesound.org/people/michael_grinnell/sounds/512471/) | michael_grinnell | CC0 1.0 | plasma gun | 8630AE76D1C6178D0FB0B9192B89326540E7B87CD3619683C2EEE1C07DFE6575 |
| [Electricity Game Sound Pack](https://opengameart.org/content/electricity-game-sound-pack), snaploop.wav | faxcorp | CC0 1.0 | lightning gun | 350F26E58C47D2F061B0AA6681C245357258CB3084BCB0C48D34DDC8FCA28CDE |
| [Toy Double Barrel Shotgun Sounds](https://opengameart.org/content/toy-double-barrel-shotgun-sounds): uncocked, cocked, equip | JumboSizedFish | CC0 1.0 | shotgun (breaking open and closing) | 383C0A1F4662ECE4D9606872086B29E903B055C93D13E6AA1EE09C5880BF7F5D, 8E227D26DFFF14B8F58294B929414C1D2DB9AC2182DDD1A60D4560DC7D967204, 55773A930282A1822C7D097E20F2B652F1070F0634C93058E392D3B30214DE15 |
| [Heavy Machine Gun](https://freesound.org/people/ShawnyBoy/sounds/165394/) | ShawnyBoy | CC0 1.0 | machinegun | B453B770B3D04C26CA3DF9D4995138CF227221556F3CE9E76AAE2E93F17ECDB3 |
| [Machine Gun 001 - single shot](https://freesound.org/people/pgi/sounds/212601/) | pgi | CC0 1.0 | machinegun | 23C64B967FBAF55744F43099D569205A92FAB7014C0A920C258FCFDE1A307CB8 |
