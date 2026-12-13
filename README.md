# Tap E opens mount inventory (Conan Exiles Enhanced)
Status: v2, Windows client / single player only. NOT yet tested in game. Installed on this PC 2026-12-12.
Change: BaseNPC.ShouldMountWhenInteract always returns false (4 bytes). Radial "Mount" is vanilla.
v1 (retoc to-zen of the whole file) made all followers vanish in game: it dropped 10 of 66 package imports.
Never rebuild BaseNPC with to-zen. v2 takes the game's original zen chunk, patches the 4 bytes, and copies the
original import list into the container header (tools/fix.py, tools/hdr.py, then retoc pack-raw).
Verified: reading v2 back gives the original file except those 4 bytes.
Server versions (WindowsServer, LinuxServer) are not built. Rebuild after any game update.
save-backup-*/ = saves copied 2026-12-12 before removing v1.

After packing, run `tools/pad.py <utoc> <ucas>`: the game fails to mount the container if the last block is not
padded to 16 bytes. The first v2 package failed this way ("Unknown mount error"). The padded package in `dist/`
has not been loaded in game yet.

The scripts were written against one scratch folder layout (`rt/`, `mod/`); adjust paths before rebuilding.
