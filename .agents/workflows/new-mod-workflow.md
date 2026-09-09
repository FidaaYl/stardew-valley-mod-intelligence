# New Mod Evaluation & Ingestion Workflow

## Objective
Thoroughly inspect, validate, test, and report on a newly acquired mod before allowing it into the active mod environment.

## Visual Pipeline
```
SCAN
  ↓
FORENSICS
  ↓
CLASSIFICATION
  ↓
DEPENDENCIES
  ↓
VERSION CHECK
  ↓
ASSET ANALYSIS
  ↓
CONFLICT ANALYSIS
  ↓
CONFIGURATION ANALYSIS
  ↓
INSTALLATION PLAN
  ↓
SANDBOX TEST
  ↓
RUNTIME TEST
  ↓
VISUAL TEST
  ↓
REPORT
```

## Step-by-Step Procedure

### Step 1: Scan & Security Gate
- **Agent**: Security Agent | **Skill**: `security-analysis`
- **Action**: Check archive for zip bombs, path traversal, and malicious PE binary APIs.
- **Gate**: If `BLOCKED`, abort workflow immediately and alert user.

### Step 2: Forensics
- **Agent**: Mod Forensics Agent | **Skill**: `mod-forensics`
- **Action**: Unpack into staging, extract `manifest.json`, compute SHA-256 digests, and determine framework type.
- **Evidence**: Emit `NormalizedModManifest` (`KNOWN`).

### Step 3: Classification
- **Agent**: Mod Forensics Agent | **Skill**: `mod-classification`
- **Action**: Categorize mod into extensible taxonomy (furniture, crops, UI, etc.).

### Step 4: Dependencies
- **Agent**: Dependency Agent | **Skill**: `dependency-analysis`
- **Action**: Reconcile required, optional, and incompatible dependencies against installed mods.
- **Gate**: If a required dependency is missing, mark as `BLOCKED_MISSING_DEPENDENCY`.

### Step 5: Version Check
- **Agent**: Dependency Agent | **Skill**: `version-compatibility`
- **Action**: Match mod semver against current Stardew Valley and SMAPI versions.

### Step 6: Asset Analysis
- **Agent**: Asset Intelligence Agent | **Skill**: `asset-analysis`
- **Action**: Map all patch targets, `EditImage` bounds, `EditData` fields, and new assets.

### Step 7: Conflict Analysis
- **Agent**: Conflict Agent | **Skill**: `conflict-analysis`
- **Action**: Cross-reference asset targets against active asset provenance graph.
- **Evidence**: Emit `ConflictReport` if overlapping loads or destructive edits exist.

### Step 8: Configuration Analysis
- **Agent**: Configuration Agent | **Skill**: `configuration-analysis`
- **Action**: Parse `config.json` / `configSchema`. Translate settings into plain language and check against user vanilla preferences.

### Step 9: Installation Plan Formulation
- **Agent**: Installation Agent | **Skill**: `installation-analysis`
- **Action**: Generate transactional staging plan on Disk D.

### Step 10: Sandbox Test Environment Provisioning
- **Agent**: Sandbox Agent | **Skill**: `sandbox-testing`
- **Action**: Create clean sandbox run on Disk D (`.sandbox/runs/<id>`), mount mod and clean save fixture.

### Step 11: Runtime Test
- **Agent**: Runtime QA Agent | **Skill**: `runtime-testing`
- **Action**: Boot SMAPI in headless test mode. Monitor log stream for errors, crashes, or unhandled exceptions.
- **Gate**: If startup crashes, halt and report stack trace.

### Step 12: Visual & Gameplay Test
- **Agent**: Gameplay QA Agent & Visual QA Agent | **Skills**: `gameplay-testing`, `visual-qa`
- **Action**: Execute category-specific scenario (e.g. enter farmhouse, place item), take screenshot, run CV diff.
- **Evidence**: Emit visual QA rating (`PASS`, `WARNING`, `FAILURE`, `UNKNOWN`) and confidence score.

### Step 13: Synthesis & User Report
- **Agent**: Integration Agent
- **Action**: Compile full diagnostic report with clear recommendations and interactive installation prompt.
