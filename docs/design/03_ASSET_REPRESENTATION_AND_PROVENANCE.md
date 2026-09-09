# Asset Representation & Provenance Engine

## 1. Asset Representation Model
Stardew Valley assets exist across multiple data representations:
1. **2D Texture Sheets**: RGBA PNG bitmaps (e.g. `LooseSprites/Cursors`, `Maps/springobjects`, `Characters/Abigail`).
2. **Typed Data Dictionaries (1.6)**: C# JSON dictionaries (e.g. `Data/Objects`, `Data/Crops`, `Data/Characters`, `Data/Buildings`, `Data/Shops`).
3. **Tile Maps**: TMX / TBIN tile grids containing layer definitions (`Back`, `Buildings`, `Front`, `AlwaysFront`), tile properties (`Passable`, `Water`), and object layers (warps, spawn points).
4. **Dialogue & String Tables**: Key-value localization maps (e.g. `Characters/Dialogue/Abigail`).
5. **Audio Soundbanks**: XACT `.xwb` and `.xsb` wave banks and custom stream audio.

---

## 2. Coordinate Systems & Geometry

### 2.1 Texture Sheet Coordinate Space
Textures in Stardew Valley follow pixel-grid conventions:
- Origin $(0, 0)$ is the top-left corner.
- Standard tiles: $16 \times 16$ pixels.
- Character sprites: Typically $16 \times 32$ pixels per animation frame.
- Portraits: Typically $64 \times 64$ pixels per expression frame.
- High-resolution packs (HD Portraits): Scaled by $2\times, 4\times, 8\times$ (e.g. $128 \times 128, 256 \times 256$).

### 2.2 Modern 1.6 Data Dictionary Paths
The asset engine maps legacy paths to canonical Stardew 1.6 dictionary keys:
```
Legacy Path (1.5.6)                Canonical Path (1.6+)
────────────────────────────────   ─────────────────────────────
Data/ObjectInformation.xnb   ───>  Data/Objects
Data/Crops.xnb               ───>  Data/Crops
Data/BigCraftablesInfo.xnb   ───>  Data/BigCraftables
Data/NPCDispositions.xnb     ───>  Data/Characters
Data/CookingRecipes.xnb      ───>  Data/CookingRecipes
Data/CraftingRecipes.xnb     ───>  Data/CraftingRecipes
```

---

## 3. The Asset Provenance Engine

The **Asset Provenance Engine** is responsible for computing the exact chronological transformation pipeline for every game asset.

### Provenance Pipeline Architecture
```
[Base Asset: Vanilla 1.6 (SHA-256: e3b0...)]
                   │
                   ▼
[Layer 1: Mod A (Priority: 100)]
  - Action: EditImage
  - BoundingBox: [0, 0, 16, 16]
  - Conditions: None (Global)
                   │
                   ▼
[Layer 2: Mod B (Priority: 200)]
  - Action: EditImage
  - BoundingBox: [16, 0, 16, 16]
  - Conditions: When Season == Winter
                   │
                   ▼
[Layer 3: Mod C (Priority: 300)]
  - Action: EditData
  - Target Key: "Strawberry" -> Price = 150
                   │
                   ▼
[Composite Virtual Asset State]
```

### Deterministic State Hashing
For each layer $i$ in the provenance chain:
$$\text{Hash}_i = \text{SHA-256}(\text{Hash}_{i-1} \parallel \text{ModId} \parallel \text{Operation} \parallel \text{Payload})$$
This content-addressable hash ensures that if any patch in the chain changes, all downstream composite states are invalidated and recomputed deterministically.
