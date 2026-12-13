# Mount and Inventory Swap (Conan Exiles Enhanced)

**Check out [EzSpawn](https://ezspawn.com), AI-managed game server hosting.**

Version 1.1.0. Formerly "Tap E Opens Mount Inventory".

- **Tap E** on your saddled mount opens its inventory. It no longer mounts you.
- **Mount** from the hold-E radial menu ("Mount").

## Install
The server and every player need the same `MountInventorySwap.pak`.

1. Download the zip from the [Releases page](../../releases/latest) and unzip it.
2. Put `MountInventorySwap.pak` in `ConanSandbox/Mods/` (game folder, or server folder).
3. Add a line `*MountInventorySwap.pak` to `ConanSandbox/Mods/modlist.txt` (create the file if it is missing).
   If the short name does not load, use the full path to the pak.
4. Restart. Server owners: back up your save database first.

**Upgrading from 1.0.0:** delete the `TapOpensInventory.pak` line and file. The server and every player
must switch at the same time, or joining fails with a mod mismatch.

To remove it, delete the line from `modlist.txt` and restart.

## Status
- 1.0.0 (same code change, old name): tested in game in single player and on a live dedicated server.
- 1.1.0: the Linux dedicated server loads the mod and the map starts. Not played in game yet.
- Windows dedicated server: built, never run.

## Compatibility
Replaces the game's `BaseNPC` blueprint, so it conflicts with any other mod that replaces it.
A game update that changes `BaseNPC` needs a rebuild; remove the mod after an update until then.

## What it changes
`BaseNPC.ShouldMountWhenInteract` always returns false: 4 bytes, patched into each platform's original cooked file.
The package is a modified copy of a Funcom game asset. Unofficial, not affiliated with Funcom.

## Rebuild
`tools/build.py <Paks dir> <Windows|WindowsServer|LinuxServer> <work dir> <out dir>` per platform, then
`tools/package.py` and `repak pack --version V11 --mount-point ../../../ConanSandbox/Mods/`.
The work dir holds `retoc.exe` (UE5.8 fork) and `oo2core_9_win64.dll`. Each platform folder also needs a `.pak`
holding `Content/Mods/MountInventorySwap/AssetRegistry.bin` (an empty registry, not a zero-byte file), plus `modinfo.json`; copy them from a release.
Do not rebuild `BaseNPC` with `retoc to-zen`: it drops package imports and followers disappear in game.
