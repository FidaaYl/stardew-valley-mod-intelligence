---
name: asset-provenance
description: Computes the complete lineage and patch execution pipeline for every game asset across all active mods.
---

# Asset Provenance Skill (`asset-provenance`)

## Purpose & Scope
Answers the fundamental conflict diagnosis question: **"What changed this asset, in what order, and why?"**

## Provenance Pipeline Model
For any game asset (e.g., `Characters/Abigail`, `Maps/FarmHouse`, `Data/Crops`):
```
[Base Asset State: Vanilla 1.6 (SHA-256: 8a4b...)]
       │
       ▼
[Layer 1: ModAuthor.BaseRecolor]
  - Operation: EditImage (Bounds: [0, 0, 128, 256])
  - Priority: Default (LoadOrder: 100)
       │
       ▼
[Layer 2: ModAuthor.SeasonalOutfits]
  - Operation: EditImage (Condition: Season == Winter)
  - Priority: High (LoadOrder: 200)
       │
       ▼
[Final Resulting Virtual Asset State]
```

## Conflict Tracing
- Identifies every mod that writes to the exact same asset.
- Checks for overlapping `ToArea` rectangles on texture sheets.
- Flags silent overrides where a subsequent mod obliterates a previous mod's edits without cooperative patching.
