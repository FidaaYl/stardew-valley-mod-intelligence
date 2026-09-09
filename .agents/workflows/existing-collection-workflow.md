# Existing Collection Audit Workflow

## Objective
Audit an existing mod collection (50–500+ mods) to establish a comprehensive mod database, dependency graph, asset provenance map, and conflict risk assessment.

## Visual Pipeline
```
SCAN ALL MODS
  ↓
BUILD MOD DATABASE
  ↓
BUILD DEPENDENCY GRAPH
  ↓
BUILD ASSET GRAPH
  ↓
BUILD PROVENANCE
  ↓
DETECT CONFLICTS
  ↓
GENERATE RISK REPORT
```

## Step-by-Step Procedure

### Step 1: Scan All Mods
- **Agent**: Mod Forensics Agent | **Skill**: `mod-forensics`
- **Action**: Iterate over every subfolder in the target `Mods/` directory. Record manifests, files, and hashes.

### Step 2: Build Mod Database
- **Agent**: Mod Forensics Agent & Project Architect | **Skill**: `mod-classification`
- **Action**: Normalize metadata and categorize every mod in the library into structured records.

### Step 3: Build Global Dependency Graph
- **Agent**: Dependency Agent | **Skill**: `dependency-analysis`
- **Action**: Construct complete DAG. Identify missing libraries, version mismatches, and circular dependencies. Determine optimal load order.

### Step 4: Build Granular Asset Graph
- **Agent**: Asset Intelligence Agent | **Skill**: `asset-analysis`
- **Action**: Parse all Content Patcher actions, Alternative Texture packs, and data injections across the collection.

### Step 5: Build Asset Provenance Pipelines
- **Agent**: Asset Intelligence Agent | **Skill**: `asset-provenance`
- **Action**: Connect asset modification layers in order of SMAPI load priority. Record every mod touching each shared asset.

### Step 6: Multi-Tier Conflict Detection
- **Agent**: Conflict Agent | **Skill**: `conflict-analysis`
- **Action**: Identify duplicate `Load` collisions, overlapping tilesheet patches, conflicting warp points, and conflicting config settings.

### Step 7: Risk Report Generation
- **Agent**: Integration Agent
- **Action**: Produce an executive collection health report:
  - Critical blocking issues.
  - Silent visual overrides detected.
  - Recommended configuration adjustments.
  - Redundant or duplicate mods.
