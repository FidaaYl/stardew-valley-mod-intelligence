# Data Models & Database Architecture

## 1. Relational Database Design (SQLite 3 on Disk D)
The system persists library state, asset graphs, patch definitions, conflict records, test execution logs, and evidence records in an embedded **SQLite 3 database** located at:
`D:\stardew-valley-mod-intelligence\.storage\library.db`

### Database Engine Configuration
* **Journal Mode**: `WAL` (Write-Ahead Logging) for high concurrency between background scanners and the UI.
* **Synchronous**: `NORMAL` for near-instant write performance with crash resilience.
* **Foreign Keys**: `PRAGMA foreign_keys = ON;` strictly enforced.
* **Encoding**: `UTF-8`.

---

## 2. Entity-Relationship Diagram (ERD)

```
┌─────────────────┐       1:N       ┌──────────────────────┐
│      mods       │────────────────<│    mod_categories    │
└────────┬────────┘                 └──────────────────────┘
         │ 1:N
         ├─────────────────────────<┌──────────────────────┐
         │                          │   mod_dependencies   │
         │ 1:N                      └──────────────────────┘
         ├─────────────────────────<┌──────────────────────┐
         │                          │      mod_files       │
         │ 1:N                      └──────────────────────┘
         ├─────────────────────────<┌──────────────────────┐
         │                          │    patch_actions     │>──────┐
         │                          └──────────────────────┘       │
         │ 1:N                                                     │
         ├─────────────────────────<┌──────────────────────┐       │
         │                          │  detected_conflicts  │       │
         │                          └──────────────────────┘       │
         │                                                         │ N:1
         │                                  ┌──────────────────┐   │
         │                                  │   game_assets    │<──┘
         │                                  └────────┬─────────┘
         │                                           │ 1:N
         │                                           ▼
         │                          ┌──────────────────────────┐
         └─────────────────────────<│ asset_provenance_layers  │
                                    └──────────────────────────┘

┌─────────────────┐       1:N       ┌──────────────────────┐
│    test_runs    │────────────────<│   evidence_records   │
└─────────────────┘                 └──────────────────────┘

┌──────────────────────┐
│   backup_snapshots   │ (Content-Addressable Storage Ledger)
└──────────────────────┘
```

---

## 3. Core Domain Entities & Value Objects

### 3.1 `ModEntity` (Entity)
Represents a managed mod in the library:
- `ModId`: Integer primary key.
- `UniqueId`: Unique reverse-DNS identifier (e.g. `Pathoschild.ContentPatcher`).
- `Version`: Semver value object (`Major.Minor.Patch[-Prerelease]`).
- `InstallationType`: Enum (`SMAPI_STANDARD`, `CONTENT_PATCHER_PACK`, `ALTERNATIVE_TEXTURES_PACK`, `FASHION_SENSE_PACK`, `FRAMEWORK_CUSTOM`, `MANUAL_XNB`, `ROOT_DEPLOYMENT`).
- `Categories`: Set of `ModCategory` values.

### 3.2 `BoundingBox` (Value Object)
Defines target rectangles on sprite sheets and tilesheets:
- `X`: Horizontal offset in pixels.
- `Y`: Vertical offset in pixels.
- `Width`: Pixel width.
- `Height`: Pixel height.
- `Intersects(BoundingBox other)`: Computes 2D intersection.

### 3.3 `AssetPatch` (Entity)
Represents a discrete transformation instruction on an asset:
- `PatchId`: Integer primary key.
- `Operation`: Enum (`Load`, `EditImage`, `EditData`, `Include`, `Patch`, `TextOperations`).
- `TargetAsset`: Canonical path (e.g. `Data/Crops`, `Maps/FarmHouse`).
- `Area`: Optional `BoundingBox` (for `EditImage`).
- `DataKey`: Optional dictionary key (for `EditData`).
- `Conditions`: Set of Content Patcher token rules (`When: { Season: "Spring" }`).
- `Priority`: Integer determining evaluation sequence.

### 3.4 `EvidenceRecord` (Value Object)
Formal diagnostic proof:
- `EvidenceId`: String identifier (`EVD-YYYY-XXXX`).
- `Source`: Tool or subsystem that produced the observation.
- `Observation`: Human-readable factual statement.
- `TestLevel`: Level 1 through 9.
- `EpistemicStatus`: `KNOWN` | `INFERRED` | `UNKNOWN`.
- `Confidence`: Floating-point scalar $[0.0, 1.0]$.
- `Artifacts`: File links to screenshots, AST snippets, or log lines.
