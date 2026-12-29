# TotK 1.4.3: native 1080p docked (RomFS data mod)

Docked, the game renders its 3D at `ResolutionParam.Console_Main.BaseResolution` (1600x900) and builds a
1920x1080 final image from it. This mod sets that base to 1920x1080 in
`Pack/Bootup.Nin_NX_NVN.pack.zs` → `System/GameGraphics/ModelSceneExtensionParam/Default.game__gfx__ModelSceneExtensionParam.bgyml`
(4 bytes; the SARC layout and every size stay the same, so the resource size table is untouched; recompressed with
`pack.zsdic`, dictionary id 3). The palette stays `Console_900` (levels 1.0 / 0.8978 / 0.8), so dynamic
resolution now steps down from 1080p. The game's own `Console_InvalidDynamicResolution` mode already uses 1920x1080.

Make it from an extraction (writes the pack only, no other game data):

    python3 -I make_mod.py <nxnative source> <build>/extract/v720896/RomFS.img <mod>/romfs/Pack/Bootup.Nin_NX_NVN.pack.zs

Use it as a RomFS overlay (NX2Apple: `<library>/mods/0100F2C0115B6000/1080p Rendering/romfs`, switched on in the
game's mods list; otherwise `DM_ROMFS_OVERLAY=<mod>/romfs`). Keep `DM_RENDER_SCALE` at 1.0: the view-size stub
above 1.0 crashes on loading into play (upstream #2586).

Checked on the M6 (2026-12-29): the scene G-buffer is 1920x1080 with the mod (1600x896 without), 9 minutes of play,
60 fps, GPU p50 about 12.7 ms, no crash.
