---
name: conflict-analysis
description: Detects structural, visual, map, UI, configuration, and data conflicts between two or more mods using deterministic collision formulas.
---

# Conflict Analysis Skill (`conflict-analysis`)

## Purpose & Scope
Identifies true functional and visual collisions across mod collections. **Strict Rule: Never assume two mods conflict simply because they are in the same category.**

## Deterministic Collision Equations & Rules

### 1. Hard Technical Collisions
- **Exclusive Loader Collision**: If two active mods declare a `Load` action on the identical target asset:
  $$\text{Target}(\text{Mod}_A) == \text{Target}(\text{Mod}_B) \land \text{Action}_A == \text{Load} \land \text{Action}_B == \text{Load}$$
  Content Patcher will abort loading with a fatal error. Severity: `BLOCKING`.
- **Duplicate UniqueID / Token Collision**: Two mods registering the identical item ID, NPC name, or custom token key without namespace prefixing.

### 2. Sprite Sheet & Visual Overlap Collision (`EditImage`)
- When two mods apply `EditImage` to the same texture asset without mutually exclusive conditions:
  Let target rectangle $R_A = [x_A, y_A, w_A, h_A]$ and $R_B = [x_B, y_B, w_B, h_B]$.
  Collision occurs if bounding boxes intersect:
  $$\max(x_A, x_B) < \min(x_A + w_A, x_B + w_B) \land \max(y_A, y_B) < \min(y_A + h_A, y_B + h_B)$$
  - If conditions are identical or unconditional: The mod with higher load priority completely obliterates the lower mod's pixels (Silent Visual Override).
  - Severity: `VISUAL_GLITCH` or `COSMETIC_OVERRIDE`.

### 3. Data Dictionary Key & Field Collisions (`EditData`)
- In Stardew Valley 1.6 dictionaries (`Data/Objects`, `Data/Crops`, `Data/Characters`, `Data/Shops`):
  - **Key Overwrite**: Mod A and Mod B edit the same dictionary entry key (e.g. `Data/Objects -> "Strawberry"`).
  - If both edit the same subfield (e.g. `Price` or `Texture`), the subsequent patch silently overwrites the previous value.
  - If they edit disjoint subfields (e.g. Mod A edits `Price`, Mod B edits `Description`), they can coexist cleanly.

### 4. Map Tile, Warp & Pathing Collisions
- **Warp Overwrite**: Mod A sets Warp on tile $(x, y)$ to `CustomMapA`; Mod B sets Warp on $(x, y)$ to `CustomMapB`.
- **Impassable Tile Placement**: Mod A adds an impassable building or decorative bench on a tile that is listed in an NPC's schedule path in Mod B, inducing infinite walk-in-place animation.
- **Tile Property Stripping**: Mod A edits map layer `Back` without preserving tile properties (`Water`, `Passable`, `Diggable`).

### 5. Configuration Contradictions
- Mod A disables vanilla farmhouse upgrades while Mod B requires farmhouse cellar upgrades.

## Output Schema
Emits validated `schemas/conflict-report-schema.json` entries citing affected assets, colliding bounding boxes/keys, and concrete remediation options.
