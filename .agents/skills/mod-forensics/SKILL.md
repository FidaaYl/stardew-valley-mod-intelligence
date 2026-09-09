---
name: mod-forensics
description: Deterministic structural analysis of unknown Stardew Valley mod archives, modern 1.6 data dictionaries, manifests, entry DLLs, and legacy deprecations.
---

# Mod Forensics Skill (`mod-forensics`)

## Purpose & Scope
Performs deep, deterministic static inspection of unknown mod archives or directory trees. Produces a normalized manifest conforming to `schemas/mod-manifest-schema.json`.

## Analytical Procedures

### 1. Modern Stardew Valley 1.6 Data Dictionary Mapping
Stardew Valley 1.6 refactored game data into typed C# dictionaries. The forensics parser maps patch targets against canonical 1.6 paths:
- `Data/Objects` (replaces legacy `Data/ObjectInformation`)
- `Data/Crops` (modern season lists and harvest IDs)
- `Data/Characters` (replaces legacy NPC definition strings)
- `Data/BigCraftables` (replaces `Data/BigCraftablesInformation`)
- `Data/Buildings`, `Data/Shops`, `Data/TriggerActions`, `Data/SpecialOrders`

### 2. Legacy Framework Deprecation Screening
- **PyTK / TMXLoader**: Strictly deprecated and broken in Stardew Valley 1.6+. If a mod depends on PyTK or TMXLoader without a 1.6 update, flag as `FATAL_DEPRECATION_INCOMPATIBLE`.
- **Json Assets (JA) vs Native 1.6**: Flag legacy JA packs that should be converted to native CP 1.6 data modding.
- **Dynamic Game Assets (DGA)**: Check for 1.6 compatibility status.

### 3. Framework Fingerprinting
- **Content Patcher (CP)**: `content.json` with `ContentPackFor.UniqueID == "Pathoschild.ContentPatcher"`. Parse `Format` version (e.g. `2.0.0+` required for 1.6).
- **Alternative Textures (AT)**: `textures/` folder with `texture.json`.
- **Fashion Sense (FS)**: Clothing/hair definitions with Fashion Sense manifest.
- **SpaceCore / Custom Frameworks**: Inspect C# entry DLL for custom API registrations.
- **Legacy XNB**: `.xnb` files in `Content/` hierarchy without manifests.

### 4. Binary Static Inspection
- Scan entry `.dll` with IL metadata reader for referenced assemblies (`StardewValley`, `StardewModdingAPI`, `0Harmony`).
- Extract Harmony patch annotations to discover which core game methods are hooked.
