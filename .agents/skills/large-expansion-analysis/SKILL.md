---
name: large-expansion-analysis
description: Analyzes multi-system expansions (e.g. SVE, Ridgeside Village, East Scarp) and coordinates their complex patches with smaller mods.
---

# Large Expansion Analysis Skill (`large-expansion-analysis`)

## Purpose & Scope
Evaluates mega-mods that touch dozens of game subsystems simultaneously. **Strict Rule: Do not automatically classify large expansions as incompatible with other mods.**

## Multi-System Auditing
1. **World Map Injections**:
   - Audit new map files and pathing connections into vanilla maps (e.g., Bus Stop, Forest, Mountain).
   - Verify that custom warp coordinates do not conflict with smaller standalone building/farm mods.
2. **NPC Schedules & Spawns**:
   - Check custom NPC walking routes against modified town or mountain layouts.
   - Detect walking path collisions or impassable obstacles.
3. **Event IDs & Triggers**:
   - Audit custom event IDs across all event files to detect ID collisions with other story mods.
4. **Data Dictionary Scalability**:
   - Verify integration into `Data/Objects`, `Data/Crops`, and `Data/CookingRecipes` without key collisions.
