---
name: visual-qa
description: Computer vision and perceptual diffing skill for detecting missing textures, broken tilesheets, seasonal desync, and farmhouse spouse room misalignment.
---

# Visual QA Skill (`visual-qa`)

## Purpose & Scope
Performs objective visual analysis of rendered in-game screenshots and asset sprites. **Strict Rule: Games can run without errors while looking visually broken.**

## Objective Anomaly Detection

### 1. Missing Texture & Fallback Patterns
- Detect magenta/black checkerboard textures (`#FF00FF` / `#000000`).
- Detect pure solid white or solid cyan untextured rectangular regions.
- Detect transparent bounding boxes where sprites are expected.

### 2. Tilesheet Coordinate Shifts & Grid Bleed
- Detect tile bleeding or split-tile alignment errors along 16x16 / 32x32 pixel grid boundaries.
- Inspect spritesheet dimensions (e.g. mod provided a 256x256 sheet where 512x512 was expected).

### 3. Seasonal Texture Desync
- Detect unseasonal visual assets (e.g. bright green Spring grass/trees rendered during Winter snow, or snow-covered roof tiles in Summer).
- Verify that seasonal conditional patches (`When: { Season: "Winter" }`) swap the underlying texture correctly.

### 4. Farmhouse & Spouse Room Alignment
- Inspect FarmHouse Level 1, 2, 3 upgrades.
- Verify spouse room attachment anchor (tile coordinate `29, 1` or dynamic anchor). If spouse room is misaligned, detect visual gap, black void seams, or wall clobbering.
- Verify cellar entrance staircase alignment.

### 5. Crop Growth Stage Sprite Offsets
- Verify 16x32 crop growth stage sprites. Detect 1-4px vertical floating or sinking into tilled dirt tiles.

## Output Classification
Every Visual QA evaluation must emit one of four objective ratings:
* **`PASS`**: Visual state matches expected boundaries and contains zero graphical anomalies.
* **`WARNING`**: Minor visual delta detected; potentially intentional artistic styling.
* **`FAILURE`**: Clear structural corruption, missing texture, black void, or misaligned seam.
* **`UNKNOWN`**: Ambiguous rendering; requires human visual review.
- Must include a numerical confidence score (e.g., `0.95`).
