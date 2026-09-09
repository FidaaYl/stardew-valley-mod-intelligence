# Installation, Configuration & Version Matrix Architecture

## 1. The Transactional Installation Model
Mod installations must be **atomic, predictable, and reversible**.

### 1.1 Physical Destination Routing
The installation engine resolves physical destinations based on mod classification:
* **Standard SMAPI Mod**: `Stardew Valley/Mods/<Author.ModName>/`
* **Content Patcher Pack**: `Stardew Valley/Mods/<ModFolder>/`
* **Alternative Textures Pack**: `Stardew Valley/Mods/<ModFolder>/`
* **Fashion Sense Pack**: `Stardew Valley/Mods/<ModFolder>/`
* **Root Executables / Shaders**: `Stardew Valley/` (Game Root directory alongside `Stardew Valley.exe`)
* **Audio Wave Banks**: `Stardew Valley/Content/XACT/`
* **Legacy XNB Overwrites**: `Stardew Valley/Content/<Subpath>/` (Triggers mandatory CAS backup)

### 1.2 Two-Phase Transaction Lifecycle
```
[User Selects Mod]
       │
       ▼
[Phase 1: Prepare & Dry-Run]
  1. Compute required disk space on Disk D.
  2. Scan archive for zip bombs / path traversal.
  3. Decompose multi-module bundles ([CP] Mod, [AT] Mod).
  4. Identify files that would overwrite existing assets.
  5. Snapshot existing files to Content-Addressable Storage (CAS) vault.
  6. Present complete physical change diff to user.
       │
       ▼ (User Confirms)
[Phase 2: Atomic Execution]
  1. Write new files to staging directory on Disk D.
  2. Perform atomic filesystem swap / copy into game directories.
  3. Verify SHA-256 checksums of written files against archive hashes.
  4. IF error occurs: Initiate immediate rollback restoring snapshot.
  5. IF success: Commit transaction log and update database.
```

---

## 2. Configuration & User Intent Model

### 2.1 Configuration Sources
The configuration engine synthesizes settings from three sources:
1. Active `config.json` on disk.
2. Content Patcher `ConfigSchema` definitions inside `content.json`.
3. Generic Mod Config Menu (GMCM) registrations extracted via C# IL analysis.

### 2.2 User Intent Posture
The engine models the user's philosophical posture toward game changes:
* **Posture A: Vanilla Preservation**:
  - The user prefers vanilla aesthetics and mechanics unless intentionally enhanced.
  - The engine flags mod configurations that disable vanilla features or replace core portraits by default, suggesting setting them to `false`.
* **Posture B: Complete Aesthetic Overhaul**:
  - The user intentionally desires complete replacement of vanilla textures.
  - The engine ensures that overhaul packs don't silently conflict with each other.

---

## 3. Game-Version & Framework Matrix

| Runtime Dimension | Legacy Stardew (1.5.6) | Modern Stardew (1.6.0 - 1.6.14+) |
| :--- | :--- | :--- |
| **.NET Runtime** | .NET Framework 4.5.2 / .NET 5 | **.NET 6 / .NET 8 (CoreCLR)** |
| **SMAPI Version** | SMAPI 3.18.x and earlier | **SMAPI 4.0.0+** |
| **Content Patcher** | Format: 1.29.0 and earlier | **Format: 2.0.0+** |
| **Game Data Model** | Raw strings in `Data/*.xnb` | **Typed C# Dictionaries in `Data/*`** |
| **PyTK / TMXLoader**| Supported | **FATAL DEPRECATION** (Crashes 1.6) |
| **Json Assets (JA)**| Primary custom item framework | **Legacy** (Replaced by native 1.6 CP) |
| **Mod Path Rule** | Raw file extensions allowed | **Extensions forbidden in CP 2.0 targets** |
