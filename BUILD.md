# The Legend of Zelda Breath of the Wild (01007EF00011E000)

Source: NX2Apple e6a02ea6 (upstream a662f29e) + same-pass feedback c692ba05 + depth copy + footprint controls and Deep footprints setting + anisotropic filtering + the Gerudo Tower crash fix (upstream f2b1d20f, #2892; a stub in dm/games/01007EF00011E000/patches.py, model_cmd_pool_round). The settings row and its defaults are in dm/games/settings.tsv here.

- Shader chain of the app: f3ceca86cac5
- Branch: game/01007EF00011E000 (1ebcb80b)
- Game version: v1114112

Host only (keeps the shaders):

    make -C dm/host GAME=01007EF00011E000 dmhost
    cp dm/host/dmhost ../01007EF00011E000.app/Contents/MacOS/dmhost
    codesign --force --sign - ../01007EF00011E000.app

The Gerudo Tower fix is in main.patched.bin, not the host: a host-only rebuild keeps it, and a full build from this repo writes it again. The installed app had it added by hand on 2026-12-11 (stub appended at main+0x1f22a44, same words the rewriter emits).

Full game build: choose "This game's repo" under Build from in NX2Apple.
