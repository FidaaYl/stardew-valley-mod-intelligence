---
name: sandbox-testing
description: Builds isolated test environments on Disk D with symlinked read-only game assets, APPDATA environment redirection, and disposable save states.
---

# Sandbox Testing Skill (`sandbox-testing`)

## Purpose & Scope
Creates disposable, isolated runtime environments strictly on Disk D. **Strict Rule: The user's real installation and real saves must remain completely untouched.**

## Sandbox Architecture & Isolation Protocols
- Root path: `D:\stardew-valley-mod-intelligence\.sandbox\runs\<runId>\`.

### 1. Read-Only Core Mounting
- Virtual directory junctions / symlinks mount the baseline game binaries (`Stardew Valley.exe`, `StardewModdingAPI.exe`) and vanilla `Content/` in read-only mode.
- Any attempt by the game process to write to core content is sandboxed or rejected.

### 2. Mandatory APPDATA Redirection (Rogue C# Mod Protection)
- Rogue or legacy C# mods may bypass SMAPI's `--savedir` argument and query `Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData)` directly to write to `%APPDATA%\StardewValley`.
- **Mandatory Isolation Boundary**: Every sandbox execution environment variable must explicitly override:
  `APPDATA=D:\stardew-valley-mod-intelligence\.sandbox\runs\<runId>\appdata`
  `LOCALAPPDATA=D:\stardew-valley-mod-intelligence\.sandbox\runs\<runId>\localappdata`
- This guarantees that any direct file write is trapped entirely within Disk D.

### 3. Canary Save Integrity Checks
- Before launching the sandbox process, compute SHA-256 digests of all files in the user's real save directory (`%USERPROFILE%\AppData\Roaming\StardewValley\Saves`).
- Immediately upon sandbox shutdown, re-verify the real save hashes. If any hash altered, trigger an instant security lockdown and alert the user.

### 4. Disposable Test Saves
- Populate the sandboxed save directory with synthetic test saves from `templates/saves/` (e.g. `TestFarm_Day1_Spring.xml`).
- Pre-configured with known farmer inventory, wallet balance, and farmhouse tier.

### 5. Teardown & Log Capture
- Stream `smapi-internal.log` to Disk D.
- Purge temporary junctions and scratch directories after analysis is completed.
