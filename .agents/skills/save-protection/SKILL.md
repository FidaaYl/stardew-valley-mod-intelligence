---
name: save-protection
description: Manages save file backups, generates disposable test saves, and guarantees zero-touch isolation for the user's real saves.
---

# Save Protection Skill (`save-protection`)

## Purpose & Scope
Guarantees absolute safety for user save games. **Strict Rule: Never modify the user's real save during destructive testing.**

## Core Protocols
1. **Save Game Discovery & Mirroring**:
   - Discover real user saves in `%APPDATA%\StardewValley\Saves`.
   - Treat the real directory as strictly read-only during all automated operations.
2. **Deterministic Test Save Generation**:
   - Create synthetic, disposable save fixtures on Disk D (`templates/saves/`):
     - `TestFarm_Spring_Day1`
     - `TestFarm_HouseUpgraded_Level2`
     - `TestFarm_GreenhouseUnlocked`
3. **Pre-Flight Snapshot Vault**:
   - If a user requests testing against their actual save state, clone the save into a sandboxed copy on Disk D with a unique test ID (e.g., `ClonedSave_Test_20260903`).
   - Compute and verify SHA-256 checksums before and after.
