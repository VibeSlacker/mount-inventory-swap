# Tap E Opens Mount Inventory (Conan Exiles Enhanced)

Version 1.0.0.

- **Tap E** on your saddled mount opens its inventory. It no longer mounts you.
- **Mount** from the hold-E radial menu ("Mount").

## Install
The server and every player need the same `TapOpensInventory.pak`.

1. Download the zip from the [Releases page](../../releases/latest) and unzip it.
2. Put `TapOpensInventory.pak` in `ConanSandbox/Mods/` (game folder, or server folder).
3. Add a line `*TapOpensInventory.pak` to `ConanSandbox/Mods/modlist.txt` (create the file if it is missing).
   If the short name does not load, use the full path to the pak.
4. Restart. Server owners: back up your save database first.

To remove it, delete the line from `modlist.txt` and restart.

## Status
- Single player on Windows: tested in game, works.
- Multiplayer on a live dedicated server: tested in game, works so far.
- Linux dedicated server: the mod loads and the map starts.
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
holding an empty `Content/Mods/TapOpensInventory/AssetRegistry.bin`, plus `modinfo.json`; copy them from a release.
Do not rebuild `BaseNPC` with `retoc to-zen`: it drops package imports and followers disappear in game.
