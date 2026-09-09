# Broken Mod Diagnosis & Conflict Isolation Workflow

## Objective
Investigate user-reported in-game bugs (visual glitches, missing textures, broken maps, crashes) and isolate the root cause within large modpacks.

## Visual Pipeline
```
USER REPORT
  ↓
IDENTIFY AFFECTED AREA
  ↓
FIND RELEVANT ASSETS
  ↓
FIND MOD OWNERS
  ↓
CHECK CONFIGURATION
  ↓
CHECK CONFLICTS
  ↓
SANDBOX REPRODUCTION
  ↓
TEST CANDIDATES
  ↓
ISOLATE CAUSE
  ↓
RECOMMEND FIX
```

## Step-by-Step Procedure

### Step 1: Ingest User Report
- **Agent**: Integration Agent
- **Action**: Structure the bug report into affected symptom (e.g., "Farmhouse bedroom doorway missing", "Strawberry crop icon looks like a potato").

### Step 2: Identify Affected Area & Systems
- **Agent**: Mod Forensics Agent & Gameplay QA Agent
- **Action**: Map symptom to game subsystems (e.g., `Maps/FarmHouse`, `LooseSprites/Cursors`, `Data/Crops`).

### Step 3: Query Asset Provenance
- **Agent**: Asset Intelligence Agent | **Skill**: `asset-provenance`
- **Action**: Retrieve the exact list of all installed mods that write to or patch the affected assets.

### Step 4: Check Active Configurations
- **Agent**: Configuration Agent | **Skill**: `configuration-analysis`
- **Action**: Inspect active `config.json` for suspect mods to see if incompatible features are enabled simultaneously.

### Step 5: Check Known Conflict Rules
- **Agent**: Conflict Agent | **Skill**: `conflict-analysis`
- **Action**: Compare suspect mods against known conflict patterns and patch action collisions.

### Step 6: Sandbox Reproduction
- **Agent**: Sandbox Agent & Gameplay QA Agent | **Skills**: `sandbox-testing`, `gameplay-testing`
- **Action**: Spin up isolated sandbox with suspect mods and run the specific test scenario to reproduce the defect.

### Step 7: Bisection & Delta Debugging
- **Agent**: Conflict Isolation Agent | **Skill**: `conflict-isolation`
- **Action**: If multiple candidate mods exist, perform binary bisection tests to isolate the minimal 2-mod conflicting pair.

### Step 8: Root Cause Verification
- **Agent**: Visual QA Agent / Runtime QA Agent | **Skills**: `visual-qa`, `runtime-testing`
- **Action**: Verify the isolated pair produces the exact visual or runtime anomaly observed.

### Step 9: Recommend Actionable Fix
- **Agent**: Integration Agent
- **Action**: Offer user a verified remedy (e.g. toggle specific config setting, adjust load priority, install compatibility patch).
