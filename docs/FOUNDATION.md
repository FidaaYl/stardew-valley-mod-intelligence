# FOUNDATION ARCHITECTURE SPECIFICATION
**Stardew Valley Mod Intelligence Platform**  
**Specification Version:** 1.0.0 | **Date:** 2026-09-03 | **Execution Root:** Disk D (`D:\stardew-valley-mod-intelligence`)  

---

## 1. Overview & Architecture Tiering

Phase A transforms the internal architecture from a CLI-coupled tool into an enterprise-grade, headless backend ready for desktop GUI integration:

```mermaid
graph TD
    GUI[Desktop GUI<br/>Tauri / React / PySide6] -->|Async Typed Calls| SVC[Headless Service Layer<br/>ModIntelligenceEngine]
    CLI[Thin CLI Adapter<br/>stardew_mod_intel.app] -->|Command Delegation| SVC
    
    subgraph "Headless Service Subsystems"
        SVC --> JOB[Background Job Manager<br/>Thread-Safe Worker Queue]
        SVC --> VFS[Virtual Deployment Engine<br/>NTFS Hardlinks & Junctions]
        SVC --> FOR[Canonical Mechanism Forensics]
        SVC --> AST[Asset Graph & Categories]
        SVC --> CNF[Conflict Engine & Postures]
        SVC --> WAL[(SQLite Database Manager<br/>PRAGMA journal_mode=WAL)]
    end
```

---

## 2. Canonical Mod Mechanism Architecture

The platform cleanly distinguishes between **Mod Loaders** (e.g. SMAPI runtime), **Mod Frameworks** (extensibility APIs like Content Patcher, Alternative Textures, Fashion Sense, SpaceCore), and **Content Packs**:

| Mechanism Enum | Role | Required Loader | Parent Framework ID |
| :--- | :--- | :--- | :--- |
| `SMAPI_CSHARP` | `STANDALONE_PLUGIN` | SMAPI | None (Direct SMAPI assembly) |
| `CONTENT_PATCHER` | `FRAMEWORK` | SMAPI | None (Framework itself) |
| `CONTENT_PATCHER_PACK` | `CONTENT_PACK` | SMAPI | `Pathoschild.ContentPatcher` |
| `ALTERNATIVE_TEXTURES` | `FRAMEWORK` | SMAPI | None (Framework itself) |
| `ALTERNATIVE_TEXTURES_PACK` | `CONTENT_PACK` | SMAPI | `PeacefulEnd.AlternativeTextures` |
| `FASHION_SENSE` | `FRAMEWORK` | SMAPI | None (Framework itself) |
| `FASHION_SENSE_PACK` | `CONTENT_PACK` | SMAPI | `PeacefulEnd.FashionSense` |
| `JSON_ASSETS` | `FRAMEWORK` | SMAPI | None (Framework itself) |
| `JSON_ASSETS_PACK` | `CONTENT_PACK` | SMAPI | `spacechase0.JsonAssets` |
| `SPACECORE` | `FRAMEWORK` | SMAPI | None (Core API) |
| `FARM_TYPE_MANAGER` | `FRAMEWORK` | SMAPI | None (Spawn engine) |
| `XNB` | `DIRECT_ASSET_OVERWRITE` | None (Direct) | None |
| `MANUAL_OVERWRITE` | `DIRECT_ASSET_OVERWRITE` | None (Direct) | None |

---

## 3. Virtual Deployment Engine (Hardlinks & Isolation)

To support massive modpacks (35+ GB, 500+ mods) without excessive disk duplication, the `VirtualDeploymentEngine` uses:
1. **NTFS Hardlinks (`os.link`)**: Immutable assets (`.dll`, `.png`, `.tbin`, `.xnb`, static `.json`) are linked from the staging vault directly into `Mods/`. Multiple profiles pointing to the same mod consume zero additional disk space.
2. **Configuration & Writable Isolation**: Files named `config.json` or runtime log folders are **never hardlinked**. They are copied per-profile, ensuring that tweaking settings in a "Testing" profile does not bleed into "Main Save".
3. **Sub-second Profile Switching**: Switching profiles purges the active virtual links and instantiates the target profile links in $< 500\text{ms}$.

---

## 4. SQLite WAL Mode & Concurrency

The SQLite database (`library.db`) is configured with:
* `PRAGMA journal_mode = WAL;` (Write-Ahead Logging allowing concurrent readers during background writes)
* `PRAGMA synchronous = NORMAL;` (Ensures durability without excessive fsync flushes)
* `PRAGMA foreign_keys = ON;`
* `PRAGMA busy_timeout = 5000;` (Waits up to 5s before raising lock contention errors)
* **Throughput Benchmark:** 4,600+ batch writes per second.

---

## 5. Background Job & Progress Architecture

Long-running tasks (e.g. batch scanning 1,000 mods, deep asset analysis, headless test execution) run asynchronously via `JobManager`:
* **State Machine:** `QUEUED` $\rightarrow$ `RUNNING` $\rightarrow$ `COMPLETED` / `FAILED` / `CANCELLED`.
* **Progress Reporting:** Emits `progress_ratio` ($0.0 - 1.0$), current step, total steps, and status messages.
* **Subscription Hooks:** Desktop UI subscribers can listen via callbacks without blocking the UI rendering thread.
* **Cancellation Tokens:** Cooperative cancellation supported via `is_cancelled()` checks.

---

## 6. Structured Error Model & Simulation Safety

* **`StructuredAppError`**: Distinguishes user-friendly messaging (`user_message`) from technical trace data (`technical_diagnostic`), with explicit `recoverable` and `fatal` flags.
* **`ExecutionPurity` Enforcment**: Every test and runtime check carries explicit metadata:
  * `ExecutionPurity.NATIVE_VERIFIED`: Run against actual Stardew Valley / SMAPI binary.
  * `ExecutionPurity.SIMULATED`: Executed in offline mock / synthetic mode.
  * Guaranteed: Simulated test results are **never** presented as real game verified.
