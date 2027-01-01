# Submitting a mod or map

Your mod stays in your own GitHub repository, with its zip on a release there. A pull request here adds one small file that points at that release. Merging it is what puts your mod in the game's list.

## Before you start

- It runs in the current game and you have played it.
- You made everything in it, or have the right to share it. Name other people's work and its licence in a `CREDITS.txt` or `NOTICE.md` in the mod.
- Your repository says what licence your own work is under. The choice is yours, and submitting it here does not change it.
- Its `id` is not taken: look in [`manifest/`](manifest). It is up to 32 of `a-z 0-9 _ -`, and it can never change.
- It has no adult content. The game does not offer that from a list yet. A mod with adult content must say `"mature": true` in `mod.json`, and players can still unpack it by hand.
- The zip is at most 256 MiB.

You need a GitHub account, Git, and Python 3.10 or later. You do not need the game's source.

## Submit it

1. Open a [mod submission issue](https://github.com/Impulse-Arena/Mods/issues/new?template=submit-mod.yml) that says what it is, with a picture or a clip if you have one.
2. Make a public GitHub repository for your mod if it has none, such as `you/mymod`.
3. Fork this repository on GitHub, then clone your fork and start a branch:

   ```
   git clone https://github.com/you/Mods.git
   cd Mods
   git switch -c add-mymod
   ```
4. Pack your mod and write its entry. For a mod, give its folder:

   ```
   python tools/submit.py path/to/mymod --repository you/mymod --note "First release"
   ```

   For a single map, give the packed map. Its file name is its id:

   ```
   python tools/submit.py path/to/courtyard.rivetpak --repository you/courtyard --version 1.0.0 --title "Courtyard" --author "You" --about "A small duel map." --note "First release"
   ```

   Use this zip and not one made by hand. The game refuses zips laid out another way, and the entry holds this exact file's size and checksum.
5. In your own repository, create a release with the tag the command printed (`mymod-v1.0.0`), attach the zip from `build/` and publish it.
6. Commit the two changed files, push, and open a pull request:

   ```
   git add manifest/mymod.json manifest.json
   git commit -m "Add My Mod 1.0.0"
   git push -u origin add-mymod
   ```

   Write `Closes #12` in the pull request, with your issue's number.

## What happens next

A check runs on the pull request. It makes sure the entry is complete and points only at a release in the repository it names. Run it yourself with `python tools/manifest.py check`.

Then we download the release and play it. We look for a mod that works, does what it says, breaks nothing else, and holds only what its author may share. If something needs changing we say so on the pull request.

If someone else's mod is merged first and `manifest.json` conflicts, bring your branch up to date and run `python tools/manifest.py build`. It rewrites that file from the entries.

## Release an update

Raise `version` in `mod.json`, then repeat steps 4 to 6 on a new branch. Your earlier versions stay in the entry, so players can go back to one. Never replace the zip of a version that is already listed: its checksum would no longer match and nobody could install it.

## Take one back

Open a pull request that adds `"withdrawn": "reason"` to the version, or to the whole entry, and run `python tools/manifest.py build`. New players are no longer offered it. Those who have it keep it.
