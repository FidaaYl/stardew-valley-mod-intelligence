---
name: asset-analysis
description: Performs granular decomposition of asset modifications, additions, and runtime patches performed by a mod.
---

# Asset Analysis Skill (`asset-analysis`)

## Purpose & Scope
Tracks individual assets touched by a mod, cataloging the exact operation, target path, coordinates, and data keys.

## Operation Types
1. `Add`: Injects an entirely new virtual asset (e.g. `Mods/MyMod/CustomSwordTexture`).
2. `Load`: Replaces the baseline game loader for an asset (exclusive takeover).
3. `EditImage`: Overlays or splices a spritesheet rectangle onto an existing texture (defines target rectangle $x, y, w, h$).
4. `EditData`: Modifies entries in a game data dictionary (e.g., adding an item to `Data/Objects` or editing an NPC gift taste in `Data/NPCGiftTastes`).
5. `Include`: Loads external CP token files.
6. `Patch`: Applies contextual conditions (`When: { Season: "Spring" }`).
7. `Remove`: Drops or deletes vanilla data entries.

## Analysis Workflow
- Parse `content.json` action lists.
- Extract `Target` asset paths.
- For `EditImage`, record `ToArea` bounds.
- For `EditData`, record target `Fields` and keys.
- Store results in normalized asset catalog conforming to `schemas/asset-provenance-schema.json`.
