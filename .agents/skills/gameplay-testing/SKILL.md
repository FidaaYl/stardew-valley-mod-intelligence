---
name: gameplay-testing
description: Generates and executes deterministic gameplay verification scenarios tailored to a mod's specific changes.
---

# Gameplay Testing Skill (`gameplay-testing`)

## Purpose & Scope
Executes targeted in-game actions to prove that modified features work correctly during gameplay.

## Targeted Scenario Archetypes

### 1. Farmhouse & Interiors
- Warp to `FarmHouse`.
- Verify room geometry, boundary collision, and door transitions.
- Inspect placed furniture placement grid and interaction triggers.

### 2. Furniture & Objects
- Spawn test item into farmer inventory.
- Place furniture on valid tile.
- Trigger action/interaction (sit, toggle lamp, store item).
- Pick up furniture back into inventory.

### 3. Crops & Seeds
- Till dirt on farm, plant seed packet.
- Advance game time (forcing growth stages 1 through mature).
- Harvest crop.
- Verify crop item in inventory, crop icon rendering, and quality stars.

### 4. NPCs & Dialogue
- Warp to NPC's scheduled coordinate.
- Trigger conversation, verify dialogue box renders without truncation or missing portrait.
- Gift liked/disliked item and inspect reaction dialogue.

### 5. UI & Menus
- Open inventory, crafting, social, and map menus.
- Verify cursor hover tooltips, bounding boxes, and scroll functionality.
