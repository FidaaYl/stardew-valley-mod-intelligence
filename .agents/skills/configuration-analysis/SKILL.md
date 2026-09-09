---
name: configuration-analysis
description: Analyzes mod configs, GMCM integrations, and documentation, translating settings into plain language and enforcing user vanilla preferences.
---

# Configuration Analysis Skill (`configuration-analysis`)

## Purpose & Scope
Parses `config.json`, Content Patcher `ConfigSchema`, and Generic Mod Config Menu (GMCM) definitions. Explains settings clearly and ensures user intent is respected.

## Core Analytical Capabilities

### 1. Generic Mod Config Menu (GMCM) Integration
- Modern SMAPI mods register their configuration options dynamically via the GMCM API (`spacechase0.GenericModConfigMenu`).
- Inspect C# IL or documentation for GMCM registration calls (`Register`, `AddBoolOption`, `AddSectionTitle`).
- If `config.json` does not exist on disk yet (common for fresh mods before first launch), infer the default configuration from:
  - Content Patcher `ConfigSchema` default values.
  - SMAPI C# ModConfig class default field initializers.

### 2. Plain-Language Translation
- Parse technical boolean/enum keys (e.g. `EnableRusticShed: true`, `SpouseRoomVariant: "Modern"`) and produce human-readable descriptions ("Enables the rustic wood appearance for farm sheds").

### 3. User Preference Alignment
- **Vanilla Preservation Posture** (User preference: "I don't want vanilla replaced"):
  - Scan for configs with options like `ReplaceVanillaPortraits: true` or `DisableVanillaCrops: true`.
  - Alert the user and recommend setting them to `false`.
- **Intentional Replacement Posture** (User preference: "I want this mod to overhaul vanilla"):
  - Verify that replacement toggles are enabled cleanly without colliding with other overhaul mods.

### 4. Conflict Resolution via Configuration
- Many popular mods include built-in compatibility toggles (e.g. `EnableSVECompatibility: true` or `DisableBeachWarp: true`).
- The Configuration Agent identifies when toggling a config option eliminates a detected conflict.
