---
name: installation-analysis
description: Analyzes physical and logical installation requirements, handling multi-module bundles, framework packs, non-Mods destinations, and transactional plans.
---

# Installation Analysis Skill (`installation-analysis`)

## Purpose & Scope
Determines exactly where and how a mod must be deployed on the filesystem. **Strict Rule: Never assume that every mod belongs directly inside the Mods directory, or that one archive equals one mod.**

## Archive Topologies Handled

### 1. Multi-Module Bundles
- Many modern Stardew mods ship as bundles containing multiple sibling folders targeting different frameworks:
  - Archive root:
    - `[CP] ModName/` -> Target: `Mods/[CP] ModName/` (Content Patcher pack)
    - `[AT] ModName/` -> Target: `Mods/[AT] ModName/` (Alternative Textures pack)
    - `[FS] ModName/` -> Target: `Mods/[FS] ModName/` (Fashion Sense pack)
    - `Documentation/` -> Target: Do NOT copy to game directory!
- The analyzer must identify and unpack each module independently, parsing its distinct `manifest.json`.

### 2. Nested Root Directory Anomalies
- Archive contains single top-level folder: `ModName-1.0.4/ModName/manifest.json`.
- The analyzer normalizes paths so that the inner folder with `manifest.json` is deployed, not the outer wrapper.

### 3. Non-Mods Game Root Deployments
- Soundbanks (`Content/XACT/*.xwb`), custom launchers, and Reshade runtime libraries (`dxgi.dll`, `ReShade.ini`) must be placed in the game root, not inside `Mods/`.

### 4. Legacy Content Overwrites (`Content/`)
- Pure XNB replacements targeting `Stardew Valley/Content/`.
- Mandatory trigger: Invoke `xnb-manual-analysis` for SHA-256 fingerprinting and backup before creating an installation transaction.

## Transactional Installation Plan
Produces an `InstallationPlan`:
- Explicit source-to-destination file mapping.
- Disk space check on Disk D.
- Pre-flight dry run validation.
- Rollback journal for atomic undo.
