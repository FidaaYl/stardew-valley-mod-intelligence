---
name: version-compatibility
description: Analyzes multi-dimensional version compatibility across Stardew Valley game versions, SMAPI versions, and framework API specifications.
---

# Version Compatibility Skill (`version-compatibility`)

## Purpose & Scope
Validates that a mod's declared binary and API dependencies align with the target game runtime. **Strict Rule: Never invent compatibility information.**

## Multi-Dimensional Version Matrix

### 1. Stardew Valley Version Constraints
- Legacy Stardew Valley (1.5.6 and earlier): XNA/MonoGame 3.6, .NET Framework 4.5.2 / .NET 5.
- Modern Stardew Valley (1.6.0+): .NET 6 / .NET 8, MonoGame 3.8.1+, internal data refactoring (C# records, `Data/` dictionaries replacing raw strings).

### 2. SMAPI Version Compatibility
- Check `MinimumApiVersion` in `manifest.json`.
- Match against target SMAPI version (e.g. `SMAPI 4.0.0+` required for SV 1.6).

### 3. Framework Version Pairing
- Content Patcher minimum format version (`Format: "1.29.0"` vs `Format: "2.0.0"`).
- SpaceCore, JsonAssets, Expanded Preconditions Utility compatibility tables.

### 4. Architecture Compatibility
- 32-bit vs 64-bit binaries.
- Operating system native libraries (Windows `.dll`, macOS `.dylib`, Linux `.so`).

## Epistemic Standard
- If compatibility cannot be established deterministically from manifest constraints or official release notes, output must be tagged `UNKNOWN` with a prompt for sandbox test verification.
