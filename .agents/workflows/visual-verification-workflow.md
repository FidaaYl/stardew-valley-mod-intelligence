# Visual Verification Workflow

## Objective
Perform objective, multi-modal visual inspection of rendered game content to catch visual bugs that pass runtime checks without errors.

## Visual Pipeline
```
EXPECTED RESULT
  ↓
TEST GAME
  ↓
CAPTURE SCREENSHOTS
  ↓
ANALYZE ASSETS
  ↓
COMPARE VISUAL STATE
  ↓
DETECT ANOMALIES
  ↓
HUMAN REVIEW IF UNCERTAIN
```

## Step-by-Step Procedure

### Step 1: Define Expected Visual Spec
- **Agent**: Asset Intelligence Agent & Gameplay QA Agent
- **Action**: Identify the modified asset, expected sprite boundaries, coordinates, and color characteristics.

### Step 2: Drive Targeted Scenario in Sandbox
- **Agent**: Gameplay QA Agent & Sandbox Agent | **Skill**: `gameplay-testing`
- **Action**: Load disposable save fixture and warp camera directly to the modified entity (e.g. furniture item, farmhouse room, NPC).

### Step 3: High-Fidelity Screenshot Capture
- **Agent**: Gameplay QA Agent
- **Action**: Capture uncompressed frame buffer screenshots of the target visual area under controlled lighting/weather conditions.

### Step 4: Asset Bounds Extraction
- **Agent**: Visual QA Agent | **Skill**: `visual-qa`
- **Action**: Crop screenshot to target bounding box coordinates corresponding to the modified asset.

### Step 5: Perceptual & Structural Anomaly Detection
- **Agent**: Visual QA Agent | **Skill**: `visual-qa`
- **Action**: Run computer vision tests:
  - Missing texture checkerboard pattern detection (`#FF00FF` / `#000000`).
  - Blank/transparent tile detection.
  - 16x16 tilesheet alignment and seam bleed detection.
  - Perceptual diff (SSIM) against baseline reference.

### Step 6: Evidence Generation & Rating
- **Agent**: Visual QA Agent
- **Action**: Assign objective status (`PASS`, `WARNING`, `FAILURE`, `UNKNOWN`) and numerical confidence score. Record evidence with annotated bounding box.

### Step 7: Escalate Ambiguity to Human Review
- **Agent**: Integration Agent
- **Action**: If confidence is below threshold or status is `WARNING`/`UNKNOWN`, present side-by-side visual diff to the user for human confirmation.
