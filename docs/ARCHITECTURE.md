# System Architecture & Technical Design

## 1. Architectural Overview
The system follows a strict pipeline architecture separating **Deterministic Analysis** from **AI Interpretation**.

```
┌─────────────────────────────────────────────────────────────┐
│                    DETERMINISTIC LAYER                      │
│                                                             │
│  [Archive Scanner] ───> [Manifest & Framework Parsers]      │
│  (Multi-Module Packs)         │                             │
│                               ▼                             │
│  [Dependency DAG]      [Granular Asset Catalog]             │
│  (Semver & 1.6 Check)  (1.6 Data Dictionaries & Bounds)     │
│          │                    │                             │
│          ▼                    ▼                             │
│  [Topological Order]   [Asset Provenance Engine]            │
│          │                    │                             │
│          └───────────┬────────┘                             │
│                      ▼                                      │
│           [Multi-Tier Conflict Engine]                      │
│           (Intersection Math: Ra ∩ Rb ≠ ∅)                  │
│                      │                                      │
│                      ▼                                      │
│           [Configuration Engine & Intent]                   │
│           (GMCM & CP ConfigSchema Parsing)                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                    TEST HARNESS LAYER                       │
│                                                             │
│  [Sandbox Manager (Disk D)] ───> [Canary Save Verification] │
│  (APPDATA Redirection)                │                     │
│                                       ▼                     │
│  [Headless SMAPI Runner] ───────> [Runtime Log Streamer]    │
│  (Isolated Execution)                 │                     │
│                                       ▼                     │
│  [Gameplay Scenario Driver] ────> [In-Game Bot Controller]  │
│  (Targeted Scenarios)                 │                     │
│                                       ▼                     │
│  [Visual QA Engine] ───────────> [Perceptual Diffing (CV)]  │
│  (Missing Textures & Seams)           │                     │
│                                       ▼                     │
│  [Delta Debugging Engine] ──────> [Bisection Subsets]       │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                    EVIDENCE & AI LAYER                      │
│                                                             │
│  [Structured Evidence Store (JSON Schemas)]                 │
│                      │                                      │
│                      ▼                                      │
│  [Specialized AI Agents (Forensics, Conflict, Visual QA)]   │
│                      │                                      │
│                      ▼                                      │
│  [Integration Agent (Synthesis & Plain-Language Guidance)]  │
│                      │                                      │
│                      ▼                                      │
│  [Transactional Installation & Rollback Manager]            │
└─────────────────────────────────────────────────────────────┘
```

## 2. Core Subsystems

### 2.1 Forensics & Taxonomy Engine
- Unpacks archives in-memory or in isolated staging on Disk D.
- Handles multi-module bundles containing multiple sibling framework packs (`[CP] Mod`, `[AT] Mod`, `[FS] Mod`).
- Maps mod contents to modern Stardew Valley 1.6 data dictionaries (`Data/Objects`, `Data/Crops`, `Data/Characters`, etc.).
- Flags deprecated frameworks (PyTK, TMXLoader in 1.6+).

### 2.2 Dependency & Version DAG Engine
- Resolves semver requirements (`>= 1.6.0`, `< 2.0.0`).
- Computes Kahn's topological sort for load priority.
- Detects circular dependencies and missing libraries before runtime.

### 2.3 Asset Provenance Engine
- Tracks virtual asset mutations across all loaded mods.
- Records exact coordinates for `EditImage` operations and keys for `EditData`.
- Answers: *"Given asset X, who loads it, who edits it, and what is its composite state?"*

### 2.4 Multi-Tier Conflict Engine
- **Exclusive Loader Collision**: Multiple `Load` actions on identical asset targets.
- **Sprite Sheet Overlap**: Calculates bounding box intersections:
  $$\max(x_A, x_B) < \min(x_A + w_A, x_B + w_B) \land \max(y_A, y_B) < \min(y_A + h_A, y_B + h_B)$$
- **Data Key Collision**: Duplicate edits to identical keys in `Data/*` dictionaries.
- **Map Conflicts**: Colliding door/warp coordinates, impassable tiles on NPC routes, stripped tile properties.

### 2.5 Sandbox Isolation Harness
- Root location: `D:\stardew-valley-mod-intelligence\.sandbox\runs\<id>\`.
- Utilizes NTFS directory junctions and read-only symlinks to isolate the host game.
- Injects disposable saves from `templates/saves/`.
- Overrides `APPDATA` environment variable to Disk D, preventing rogue C# mods from touching real saves.
- Computes canary SHA-256 digests of real user saves before and after test execution.

### 2.6 Visual QA Computer Vision Engine
- Ingests in-game screenshots captured at precise coordinates.
- Detects missing textures (magenta/black checkerboards `#FF00FF`, solid cyan/white placeholders).
- Detects seasonal desync (unseasonal foliage or snow tiles).
- Detects farmhouse spouse room misalignments and 16x16 grid seam bleed.
- Computes Structural Similarity Index (SSIM) against clean baselines.

### 2.7 Delta Debugging (Bisection) Engine
- Implements Zeller's delta debugging algorithm for large collections (e.g. 200–500 mods).
- Prunes candidates via Asset Provenance, then recursively bisects subsets to isolate minimal 2-mod collisions.

## 3. Filesystem Discipline
All components strictly observe the Disk D boundary:
- Project root: `D:\stardew-valley-mod-intelligence\`
- Sandbox runs: `D:\stardew-valley-mod-intelligence\.sandbox\`
- Backup vault: `D:\stardew-valley-mod-intelligence\.backups\`
- Cache/Staging: `D:\stardew-valley-mod-intelligence\.cache\`
