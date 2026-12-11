# Super Mario Odyssey (0100000000010000)

Source: NX2Apple d9909881 (upstream a662f29e) + Sand Kingdom pipe fix 6fe1927e + #612 bloom sampler patch, ported (on by default, DM_NVN_SAMPLER_SNAPSHOT_PROBE=0 in env.txt turns it off; only for binds recorded this frame or the last, so the Cap Kingdom opening cutscene fog stays normal; every shader by default for Sand Kingdom's ice glow, DM_NVN_SAMPLER_SNAPSHOT_ALL=0 limits it to the four bloom shaders) + anisotropic filtering + H.264 fixes b5f200b0, f3551319 + Luncheon Kingdom lava fix (upstream d1ef5d7b, issue #3749: inverted sampler LOD clamps follow Maxwell), ported

- Shader chain of the app: f3ceca86cac5
- Branch: game/0100000000010000 (feb69d88)
- Game version: v393216

Host only (keeps the shaders):

    make -C dm/host GAME=0100000000010000 dmhost
    cp dm/host/dmhost ../0100000000010000.app/Contents/MacOS/dmhost
    codesign --force --sign - ../0100000000010000.app

Full game build: choose "This game's repo" under Build from in NX2Apple.
