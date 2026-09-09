# DESKTOP MOD MANAGER PRODUCT ARCHITECTURE
**Stardew Valley Mod Intelligence Platform**  
**Document Version:** 2.0.0 | **Date:** 2026-09-03 | **Execution Root:** Disk D (`D:\stardew-valley-mod-intelligence`)  

---

## 1. Product Vision & Executive Overview

The goal of this project is to build the definitive, modern **Desktop Mod Manager for Stardew Valley**, bridging the convenience of tools like Stardrop and Vortex with **deep compatibility intelligence**, **sub-tile asset forensics**, **deterministic sandbox testing**, and an **evidence-grounded AI assistant**.

```mermaid
graph TD
    UI[Modern Desktop GUI Shell<br/>Tauri / Rust + React / PySide6] --> API[Headless Desktop Service API<br/>stardew_mod_intel.service]
    
    subgraph "Core Product Engines"
        API --> MGR[Mod Library & Profile Engine]
        API --> FOR[Forensics & Mechanism Adapters]
        API --> AST[Asset Intelligence & Explorer]
        API --> CNF[Conflict Center & Isolation Engine]
        API --> SND[Sandbox & Runtime Runner]
        API --> VIS[Visual Gameplay QA Engine]
        API --> SEC[Safety, CAS Vault & Save Shield]
        API --> AIA[Grounded AI Assistant Layer]
    end

    subgraph "Storage & OS Layer"
        MGR --> DB[(SQLite Library DB<br/>WAL Mode)]
        SEC --> CAS[(CAS Backup Vault<br/>Disk D Storage)]
        SND --> VFS[Virtual Filesystem / NTFS Hardlinks<br/>Sub-second Profile Switching]
    end
```

---

## 2. Desktop Application UI & Layout

The user interface is designed as a clean, responsive, dark/light themed consumer desktop application:

```
+-------------------------------------------------------------------------------------------------------+
|  STARDEW MOD INTELLIGENCE                     [Active Profile: Cozy Farmhouse v1.2]   [Launch SMAPI]  |
+-------------------+-----------------------------------------------------------------------------------+
|  NAVIGATION       |  DASHBOARD OVERVIEW                                                               |
|  ---------------- |  -------------------------------------------------------------------------------  |
|  [D] Dashboard    |  Game: Stardew Valley 1.6.14  |  SMAPI: 4.1.8  |  Mods: 287 Active  | Health: 94/100 |
|  [M] Mods Library |                                                                                   |
|  [P] Profiles     |  [ 3 Updates Avail ]    [ 0 Fatal Crashes ]    [ 2 Non-Critical Overlaps ]        |
|  [C] Conflicts    |  -------------------------------------------------------------------------------  |
|  [A] Asset Tree   |  QUICK ACTIONS:                                                                   |
|  [T] Test Sandbox |  [ Install Mod Package ]  [ Run Full Health Audit ]  [ "Why is this Broken?" Mode ]   |
|  [U] Updates      |                                                                                   |
|  [D] Downloads    |  RECENT MODIFICATIONS:                                                            |
|  [S] Saves        |  * Updated 'Expanded Preconditions Utility' to 1.0.2 (Verified clean)               |
|  [L] Logs         |  * Installed 'Rustic Furniture' (1 asset modified, 0 collisions)                  |
|  [?] AI Assistant |                                                                                   |
|  [*] Settings     |  SYSTEM STATUS: All saves protected. Disk D virtual hardlinks active.            |
+-------------------+-----------------------------------------------------------------------------------+
```

---

## 3. Core Product Modules & Functional Specifications

### 3.1 Dashboard
* Displays Stardew Valley game path, detected game version, SMAPI runtime version, active profile name, installed/enabled/disabled mod counts, pending updates, and overall composite health index (0.0 - 100.0).
* Prominently highlights actionable warnings (e.g. missing dependencies, outdated frameworks, contradictory configurations) without visual clutter.

### 3.2 Mod Library & Deep Metadata Card
* Comprehensive view of every installed mod:
  * Name, unique ID, version, author, description, source link.
  * Mod Mechanism tag (`SMAPI_CSHARP`, `CONTENT_PATCHER`, `ALTERNATIVE_TEXTURES`, `FASHION_SENSE`, `XNB`).
  * Required and optional dependencies with version constraint badges.
  * Extracted asset patch count and affected categories.
  * Conflict risk tier badge (`CLEAN`, `COSMETIC_OVERRIDE`, `FUNCTIONAL_OVERLAP`, `CRITICAL_COLLISION`).
  * Enable/Disable toggle switch, favorite star, custom tags, user notes, and provenance links.
* Search and filtering: full-text instant search, filter by category, author, status, update availability, and conflict state.
* Bulk operations: enable all, disable all, export loadout manifest, verify integrity.

### 3.3 Interactive Mod Installation Experience
* Complete guided workflow:
  Import / Drop ZIP -> Scan Forensics -> Preview Changes -> Authorize -> CAS Backup -> Deploy
* **Installation Preview Modal**:
  * Shows exact breakdown: files added, vanilla assets modified, dependencies required, potential conflicts, and risk score.
  * User choices: `[Install Now]`, `[Sandbox Test First]`, `[View Conflict Details]`, `[Cancel]`.

### 3.4 Mod Profiles & Virtual Hardlink Deployment
* Profile presets: `Vanilla+`, `Cozy Farm`, `Expansions (SVE/RSV)`, `Multiplayer Safe`, `Testing/Sandbox`.
* Profiles store: enabled mod set, mod configuration overrides, custom launch arguments, and test save association.
* **Virtual Deployment Engine**: Instead of copying multi-gigabyte folders on profile switch, the engine manages NTFS directory junctions and hardlinks in `Mods/`, switching 500+ mods in sub-second time with zero extra disk usage.

### 3.5 Extensible Mod Mechanism Adapter System (`ModMechanismAdapter`)
* Decouples the **Mod Loader** (e.g. SMAPI executable) from **Mod Frameworks** (e.g. Content Patcher, Alternative Textures, Fashion Sense, Json Assets).
* Abstract Base Class:
  ```python
  class ModMechanismAdapter(ABC):
      @abstractmethod
      def can_handle(self, directory: Path) -> bool: ...
      @abstractmethod
      def extract_manifest(self, directory: Path) -> Optional[ModManifest]: ...
      @abstractmethod
      def extract_asset_patches(self, directory: Path) -> List[AssetPatch]: ...
      @abstractmethod
      def extract_config_schema(self, directory: Path) -> List[ModSettingDefinition]: ...
  ```
* New frameworks can be registered dynamically via plugins without touching core application code.

### 3.6 Conflict Center
* Categorizes conflicts across 10 distinct tiers rather than simplistic red/green binary flags:
  * Direct XNB file overwrites
  * Mutually exclusive map overhauls
  * Sub-tile bounding box sprite collisions
  * Data key collisions in `Data/Crops`, `Data/Weapons`, `Data/Objects`
  * Contradictory configuration settings
* Every conflict card displays: involved mods, affected asset, verifiable evidence, confidence score, and ranked non-destructive remediations.

### 3.7 Asset Explorer & Provenance Hierarchy
* Interactive asset tree allowing users to search any game asset (e.g. `Maps/FarmHouse`, `Characters/Abigail`, `Data/Crops`):
  Vanilla Baseline -> Patch #1 (Mod A) -> Patch #2 (Mod B - Active Override)
* Highlights operation type (`ADD`, `EDIT_IMAGE`, `EDIT_DATA`, `LOAD`), rect coordinates, and whether the modification is static or conditional.

### 3.8 "Why is this Broken?" Guided Diagnostic Mode
* Diagnostic wizard for non-technical users:
  1. *What appears broken?* (e.g. Farmhouse kitchen, crop harvest, festival event, UI menu)
  2. *Which mods modify that subsystem?* (Heuristic candidate pruning)
  3. *What changed recently?* (Recent update audit)
  4. *Reproduce in sandbox*: Launches headless verification test.
  5. *Logarithmic bisection*: Isolates minimal conflicting pair.
  6. *Plain English explanation*: Translates findings into friendly advice.

### 3.9 Visual Gameplay QA Engine
* Enforces epistemic separation: **"Game Launched Successfully" != "Mod Works Correctly"**.
* Inspects rendered screenshots for:
  * Unmapped magenta `#FF00FF` placeholder pixels
  * Blank/black void regions
  * Grid divisibility violations (16px, 64px)
  * Unexpected vanilla persistence when replacement was declared
* Dedicated `user_visual_feedback` store allowing users to flag screenshots as `"Looks correct"` or `"This is broken"`.

### 3.10 Safety, CAS Vault & Save Shield
* **Save Game Protection Shield**: Strictly prevents any modding or testing process from touching real player saves (`%APPDATA%/StardewValley/Saves/`). Enforces isolated synthetic saves.
* **Content-Addressable Backup (CAS) Vault**: Every overwritten vanilla file is backed up by SHA-256 hash in `.storage/cas_vault/`. Byte-for-byte restoration guaranteed upon uninstallation.
* **Unknown Modification Shield**: Blocks silent overwrites if a file was modified outside the mod manager.

### 3.11 High-Scale Performance Architecture (1,000+ Mods)
* SQLite Write-Ahead Logging (`WAL`) mode with indexing on `unique_id`, `file_path`, `asset_category`, and `profile_id`.
* In-memory caching for manifest metadata and patch graphs.
* Background worker queue (async / threading) for batch scanning and sandbox runs, keeping the desktop UI at 60 FPS without freezing.

### 3.12 Evidence-Grounded AI Assistant
* Dedicated desktop chat panel answering the 11 key questions.
* Epistemic discipline: tags all points as `KNOWN`, `INFERRED`, or `UNKNOWN`.
* Never invents facts; cites internal evidence; guards destructive actions behind confirmation prompts.
