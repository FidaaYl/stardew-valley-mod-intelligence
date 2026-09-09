# The 9-Level Testing Philosophy

## 1. Core Doctrine: The Layered Testing Pyramid
No single test or score can represent mod compatibility. The system evaluates mod viability across **nine distinct, independent levels**.

A mod setup must be evaluated at each tier independently. Under no circumstances may these tiers be collapsed into a single vague "compatibility score".

```
                          ▲
                         / \
                        / L9\  Conflict Isolation (Bisection)
                       /-----\
                      /  L8   \  Visual QA (CV Diffing & Defect Models)
                     /---------\
                    /    L7     \  Gameplay Testing (In-Game Scenarios)
                   /-------------\
                  /      L6       \  Runtime Testing (SMAPI Log Streaming)
                 /-----------------\
                /        L5         \  Configuration Analysis (GMCM & User Intent)
               /---------------------\
              /          L4           \  Conflict Analysis (Provenance & Math)
             /-------------------------\
            /            L3             \  Asset Analysis (1.6 Data Dictionaries)
           /-----------------------------\
          /              L2               \  Dependency Analysis (DAG & Semver)
         /---------------------------------\
        /                L1                 \  Static Analysis (Forensics & Bundles)
       /-------------------------------------\
```

---

## 2. Deep Dive: The Nine Levels

### Level 1 - Static Analysis
* **Core Question**: What does this mod physically contain?
* **Techniques**: Manifest parsing, multi-module bundle decomposition (`[CP]`, `[AT]`, `[FS]`), SHA-256 fingerprinting, PE binary header inspection, 25-category taxonomy mapping.
* **Failure Modes**: Corrupted archives, malformed JSON manifests, missing entry DLLs, zip bombs.

### Level 2 - Dependency Analysis
* **Core Question**: Can required components coexist logically?
* **Techniques**: DAG construction, semver constraint verification, Kahn's topological sort, circular dependency detection, 1.6 vs legacy framework checks.
* **Failure Modes**: Missing framework dependencies, incompatible mod declarations, duplicate mod IDs, fatal PyTK/TMXLoader deprecations.

### Level 3 - Asset Analysis
* **Core Question**: What specific assets and game systems does this mod touch?
* **Techniques**: Content Patcher action parsing (`Load`, `EditImage`, `EditData`, `Include`, `TextOperations`), coordinate bounds extraction, 1.6 dictionary key cataloging (`Data/Objects`, `Data/Crops`).
* **Failure Modes**: Malformed target asset paths, invalid rectangle coordinates, deprecated 1.5 token usage.

### Level 4 - Conflict Analysis
* **Core Question**: Does this mod structurally or logically collide with another mod?
* **Techniques**: Asset provenance pipeline tracing, exclusive `Load` detection, sprite bounding box intersection ($R_A \cap R_B \neq \emptyset$), dictionary key collision, map warp/pathing collisions.
* **Failure Modes**: Multiple mods loading the same asset, conflicting map tile properties, NPC pathing obstructions.

### Level 5 - Configuration Analysis
* **Core Question**: Do active settings create problems, clash with GMCM, or violate user preferences?
* **Techniques**: AST parsing of `config.json`, Content Patcher `ConfigSchema`, and Generic Mod Config Menu (GMCM) definitions, plain-language description generation, user intent checking (vanilla preservation vs overhaul).
* **Failure Modes**: Contradictory boolean flags, missing required configuration values, unwanted vanilla asset replacement.

### Level 6 - Runtime Testing
* **Core Question**: Does the game initialize and load cleanly without errors?
* **Techniques**: Headless/isolated sandbox SMAPI execution on Disk D, process environment isolation (`APPDATA` redirect), real-time log streaming and parsing (TRACE, DEBUG, INFO, WARN, ERR, ALERT).
* **Failure Modes**: Unhandled C# exceptions, NullReferenceExceptions during load, failed Harmony transpiler patches.
* **Crucial Rule**: *Passing Level 6 does NOT guarantee compatibility; it merely permits progression to Level 7.*

### Level 7 - Gameplay Testing
* **Core Question**: Does the modified feature actually work during active gameplay?
* **Techniques**: Headless in-game bot controller driving deterministic scenarios (warp, interact, plant, harvest, open menus).
* **Failure Modes**: Impassable doorways, broken item drop tables, unresponsive furniture interaction, event script crashes.

### Level 8 - Visual QA
* **Core Question**: Does the rendered result appear graphically and structurally correct?
* **Techniques**: Frame buffer screenshot capture, computer vision anomaly detection (magenta `#FF00FF` checkerboards, blank tiles, grid seam bleed, seasonal desync, spouse room void seams, SSIM diffs).
* **Failure Modes**: Missing textures, sprite clipping, UI text overflow, corrupted crop icons, unseasonal foliage.
* **Evaluation Ratings**: `PASS`, `WARNING`, `FAILURE`, `UNKNOWN` + confidence score.

### Level 9 - Conflict Isolation
* **Core Question**: In a collection of 300 mods, which exact pair is causing the observed problem?
* **Techniques**: Delta debugging (bisection search), candidate filtering via asset provenance, minimal reproduction packaging.
* **Failure Modes**: Undiagnosed multi-mod interaction bugs, non-reproducible race conditions.
