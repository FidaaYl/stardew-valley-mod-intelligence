# Data Models & Graph Specifications

## 1. Core Domain Entities

### 1.1 NormalizedModManifest
Standardizes mod representations across SMAPI, Content Patcher, Alternative Textures, Fashion Sense, and legacy XNB formats:
- `uniqueId`: String (unique identifier).
- `name`, `author`, `version`: Descriptive strings.
- `installationType`: Enum (`SMAPI_STANDARD`, `CONTENT_PATCHER_PACK`, `ALTERNATIVE_TEXTURES_PACK`, etc.).
- `dependencies`: List of dependency requirements with semver bounds.
- `categories`: Multi-label taxonomy classification.
- `fileManifest`: File list with relative paths, sizes, and SHA-256 hashes.

### 1.2 Dependency Directed Acyclic Graph (DAG)
Represents prerequisite and load order relationships:
$$G = (V, E)$$
Where $V$ represents mod manifests and directed edges $E = (u, v)$ represent "$u$ requires $v$".
- Nodes have version constraint attributes.
- Cycle detection via Tarjan's algorithm.
- Topological sorting determines execution order.

### 1.3 Granular Asset Node & Patch Action
Represents an individual target inside the virtual game filesystem:
- `assetPath`: Normalized path (e.g. `Data/Crops`, `Maps/FarmHouse`, `LooseSprites/Cursors`).
- `patchActions`: Ordered list of transformations:
  - `operation`: `Load`, `EditImage`, `EditData`, `Include`, `Patch`.
  - `bounds`: `[x, y, width, height]` for image splices.
  - `targetKeys`: Dictionary keys for data modifications.
  - `conditions`: Content Patcher tokens (`When: { Season: "Spring" }`).

### 1.4 Asset Provenance Chain
The composite timeline for an asset from vanilla baseline through each mod layer:
```
Vanilla Base (SHA-256)
  ──> [Mod A: EditImage (0, 0, 16, 16)]
    ──> [Mod B: EditImage (16, 0, 16, 16)]
      ──> [Composite Virtual Asset State]
```

### 1.5 Conflict Record
Formally defines collisions:
- `severity`: `BLOCKING`, `FUNCTIONAL_IMPACT`, `VISUAL_GLITCH`, `COSMETIC_OVERRIDE`, `BENIGN_DUPLICATION`.
- `conflictType`: Categorized collision mechanism.
- `resolutionOptions`: Machine-actionable remediation strategies.

### 1.6 Test Scenario Specification
Defines deterministic in-game test runs:
- `preconditions`: Required season, time, inventory items, active quests.
- `testSteps`: Headless commands (`WARP_TO_LOCATION`, `INTERACT_TILE`, `SPAWN_ITEM`, `CAPTURE_SCREENSHOT`).
- `expectedAssertions`: State checks (`ASSET_LOADED`, `TILE_PASSABLE`, `CV_DIFF_THRESHOLD`).
