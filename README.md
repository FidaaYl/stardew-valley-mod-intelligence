# Stardew Valley Mod Intelligence System

An intelligent Stardew Valley mod manager, compatibility analyzer, installation manager, sandbox tester, runtime tester, and visual QA platform.

> **Current Phase**: AI Development Environment & System Architecture Specification  
> **Storage Root**: `D:\stardew-valley-mod-intelligence`

---

## Overview

Managing modern Stardew Valley modpacks involving hundreds of mods across SMAPI, Content Patcher, Alternative Textures, Fashion Sense, SpaceCore, and legacy formats is fraught with silent conflicts. A mod collection can launch with zero errors and still suffer from missing textures, corrupted farmhouses, duplicated crops, or broken NPC schedules.

This project builds a layered, evidence-based intelligence platform that combines **deterministic static analysis**, **runtime execution**, **gameplay scenario testing**, and **visual QA** backed by an AI reasoning layer.

---

## Architecture at a Glance

```
MOD ARCHIVES / FOLDERS
  ↓
[Level 1] Deterministic Forensics & Taxonomy
  ↓
[Level 2] Dependency & Version Matrix Analysis
  ↓
[Level 3] Granular Asset & Operation Graph
  ↓
[Level 4] Asset Provenance & Multi-Mod Conflict Detection
  ↓
[Level 5] Configuration Parsing & Intent Analysis
  ↓
[Level 6] Isolated Sandbox Staging & SMAPI Runtime Testing
  ↓
[Level 7] Deterministic Gameplay Scenario Execution
  ↓
[Level 8] Computer Vision & Visual QA Diffing
  ↓
[Level 9] Bisection & Conflict Isolation Engine
  ↓
Structured Evidence Store (JSON Schemas)
  ↓
Multi-Agent Interpretation & Synthesis
  ↓
User Action Plan & Safe Transactional Installation
```

---

## Directory Structure

* `.agents/`
  * `skills/`: 20 specialized skill definitions with standardized `SKILL.md` protocols.
  * `agents/`: 16 role-based agent definitions with clear boundaries and communication protocols.
  * `workflows/`: 5 reusable operational workflows with deterministic validation gates.
* `schemas/`: Formal JSON Schemas for manifests, evidence, provenance, conflicts, and test scenarios.
* `docs/`: Comprehensive technical architecture, data models, testing philosophy, and roadmaps.
* `templates/`: Templates for test scenarios, disposable saves, and evidence logs.

---

## Key Development Documents
- [AGENTS.md](file:///D:/stardew-valley-mod-intelligence/AGENTS.md) - The Master Engineering Rules & System Constitution
- [docs/ARCHITECTURE.md](file:///D:/stardew-valley-mod-intelligence/docs/ARCHITECTURE.md) - System Design & Data Pipelines
- [docs/TESTING_PHILOSOPHY.md](file:///D:/stardew-valley-mod-intelligence/docs/TESTING_PHILOSOPHY.md) - The 9-Level Testing Pyramid
- [docs/EVIDENCE_SPECIFICATION.md](file:///D:/stardew-valley-mod-intelligence/docs/EVIDENCE_SPECIFICATION.md) - Evidence Schema & Epistemology
- [docs/AGENT_COLLABORATION.md](file:///D:/stardew-valley-mod-intelligence/docs/AGENT_COLLABORATION.md) - Multi-Agent Orchestration & Protocol
- [docs/DATA_MODELS.md](file:///D:/stardew-valley-mod-intelligence/docs/DATA_MODELS.md) - Entities, Graphs, and Relations
- [docs/ROADMAP.md](file:///D:/stardew-valley-mod-intelligence/docs/ROADMAP.md) - Implementation Roadmap for Subsequent Phases
