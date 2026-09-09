---
name: mod-classification
description: Categorizes Stardew Valley mods into an extensible, multi-label taxonomy based on structural contents, patch operations, and asset targets.
---

# Mod Classification Skill (`mod-classification`)

## Purpose & Scope
This skill deterministically assigns one or more functional categories to a mod based on parsed asset operations, tilesheet targets, data dictionaries, and framework declarations.

## Extensible Taxonomy
The system recognizes the following core categories:
1. `furniture`: Edits or injects `Data/Furniture` or custom furniture sheets.
2. `crops`: Edits or injects `Data/Crops`, `Data/GiantCrops`.
3. `crop_icons`: Targets seed packets, crop inventory icons in `Maps/springobjects`.
4. `objects`: Targets `Data/Objects` (craftables, foraged items, artisan goods).
5. `clothing`: Targets `Data/Shirts`, `Data/Pants`, `Data/Boots` or Fashion Sense garments.
6. `hairstyles`: Targets `Characters/Farmer/hairstyles` or Fashion Sense hair.
7. `portraits`: Targets `Portraits/*` (NPC conversation bust graphics).
8. `character_sprites`: Targets `Characters/*` (NPC world walking/action sprites).
9. `npcs`: Adds new character data, schedules, dialogue, and gift tastes.
10. `buildings`: Targets `Data/Buildings` or farm constructible sheets.
11. `farmhouse`: Targets `Maps/FarmHouse`, `Maps/FarmHouse_tiles`, cellar maps.
12. `farm`: Targets `Maps/Farm`, `Maps/Farm_Combat`, etc.
13. `maps`: Modifies town, forest, mountain, desert, or island world map grids.
14. `tilesheets`: Overhauls terrain, paths, flooring, outdoor tilesheets.
15. `ui`: Modifies `LooseSprites/Cursors`, menu backgrounds, dialogue boxes, toolbars.
16. `menus`: Overhauls shop interfaces, crafting menus, or inventory layouts.
17. `dialogue`: Edits `Characters/Dialogue/*` strings or speech trees.
18. `events`: Injects event scripts into `Data/Events/*`.
19. `gameplay`: SMAPI C# code altering fishing, combat, stamina, time, or farming mechanics.
20. `audio`: Injects custom ambient music, sound effects, or NPC vocalizations.
21. `shaders`: Reshade presets or custom HLSL/monogame shaders.
22. `retextures`: High-coverage recolors altering multiple world tilesets.
23. `expansions`: Multi-system expansions adding maps, NPCs, quests, and mechanics (e.g. SVE, RSV).
24. `frameworks`: DLL libraries providing APIs for other mods (e.g., SpaceCore, Content Patcher).
25. `unknown`: Unrecognized assets requiring human or runtime inspection.

## Deterministic Classification Algorithm
1. Parse all patch target strings from `content.json` (CP) or file paths (AT/FS/XNB).
2. Match targets against regex patterns mapped to taxonomy categories.
3. If C# `.dll` has no content pack, inspect assembly references:
   - Harmony method hooks on game classes (`Farmer`, `GameLocation`, `Tool`).
   - Assign `gameplay` and/or `frameworks`.
4. Assign multi-label tags with evidence citations.
