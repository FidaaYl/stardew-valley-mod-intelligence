# PRODUCT DEVELOPMENT ROADMAP
**Stardew Valley Mod Intelligence Desktop Application**  
**Roadmap Version:** 2.0.0 | **Date:** 2026-09-03 | **Execution Root:** Disk D (`D:\stardew-valley-mod-intelligence`)  

---

## 1. Development Phases Overview

The evolution from developer intelligence framework to a consumer-grade desktop mod manager is structured into 14 distinct engineering milestones:

```mermaid
graph TD
    A[Phase A: Clean Service Layer & Refactoring] --> B[Phase B: Desktop UI Shell]
    A --> C[Phase C: Mod Library Engine]
    C --> D[Phase D: Installation Pipeline]
    C --> E[Phase E: Virtual Hardlink Profiles]
    B --> F[Phase F: Dependency Center]
    D --> G[Phase G: Asset Explorer]
    G --> H[Phase H: Conflict Center]
    E --> I[Phase I: Sandbox Hardening]
    I --> J[Phase J: Runtime Headless Testing]
    J --> K[Phase K: Visual QA Engine]
    H --> L[Phase L: Grounded AI Assistant]
    C --> M[Phase M: Update & Download Center]
    B & L & M --> N[Phase N: Release & Packaging]
```

---

## Phase A — Foundation & Clean Architecture Refactoring [COMPLETED]
* **Status:** COMPLETED & VERIFIED (147 passing unit tests & benchmarks)
* **Dependencies:** None (Builds upon Phases 1–15).
* **Deliverables:**
  - Decouple monolithic `app.py` into a headless service layer (`src/stardew_mod_intel/service/engine.py`).
  - Consolidate domain models (`models/mechanism.py`).
  - Enable SQLite WAL mode for thread-safe database access.
  - Implement OS-level NTFS hardlink / junction virtual deployment engine (`VirtualDeploymentEngine`).
* **Tests:** Unit tests verifying thread concurrency and hardlink profile creation.
* **Risks:** NTFS filesystem permission differences across Windows versions.
* **Acceptance Criteria:** Profile switching of 287 mods executes in under 500ms with zero duplicate disk usage.

---

## Phase B — Desktop UI Framework & Shell
* **Dependencies:** Phase A.
* **Deliverables:**
  - Initialize modern desktop application shell (Tauri / Rust + React / TypeScript or PySide6 QML).
  - Implement dark/light theme design system (Stardew-inspired wooden/slate palette, high contrast, WCAG compliant).
  - Establish responsive sidebar navigation: Dashboard, Mods, Downloads, Profiles, Conflicts, Dependencies, Assets, Tests, Sandbox, Saves, Updates, Logs, Settings, AI Assistant.
* **Tests:** End-to-end UI rendering and navigation route tests.
* **Risks:** Cross-process IPC latency between UI frontend and Python/Rust backend.
* **Acceptance Criteria:** Desktop window renders at 60 FPS with instant route transitions.

---

## Phase C — Mod Library & Metadata Engine
* **Dependencies:** Phase A, Phase B.
* **Deliverables:**
  - Full-featured Mod Library table and grid views.
  - Deep Mod Metadata cards (manifest details, dependencies, extracted patches, conflict tags, user notes).
  - Search, multi-column sorting, category filtering, favorite tags, and bulk operations.
* **Tests:** Filtering benchmarks over 1,000+ mock mod records in under 50ms.
* **Risks:** Memory bloat when rendering thousands of mod cards.
* **Acceptance Criteria:** Virtualized list rendering maintaining 60 FPS on 1,000+ mod libraries.

---

## Phase D — Installation & Safe Transaction Pipeline
* **Dependencies:** Phase A, Phase C.
* **Deliverables:**
  - Drag-and-drop / file picker ZIP importer.
  - Interactive **Installation Preview Modal** showing files added, vanilla assets touched, dependencies required, and risk score.
  - Content-Addressable Backup (CAS) integration and atomic journal rollback.
* **Tests:** Automated simulated power-loss / disk-write failure tests verifying atomic rollback.
* **Risks:** User cancelling mid-installation.
* **Acceptance Criteria:** Corrupted or interrupted installations leave zero modified files in `Mods/`.

---

## Phase E — Profile Management Engine
* **Dependencies:** Phase A, Phase C.
* **Deliverables:**
  - Reversible profile manager (Vanilla+, Cozy Farm, Expansions, Multiplayer, Testing).
  - Profile cloning, export, import, and custom launch parameter configuration.
  - Instant deployment via NTFS hardlinks.
* **Tests:** Profile switching idempotence tests across 500 mods.
* **Risks:** Locked files when game process is still terminating.
* **Acceptance Criteria:** Profile switch automatically checks for running game process and safely replaces directory links.

---

## Phase F — Dependency & Version Intelligence
* **Dependencies:** Phase A, Phase C.
* **Deliverables:**
  - Interactive Dependency Graph viewer showing tree relationships and required frameworks.
  - SemVer compatibility warnings and missing dependency alerts.
  - One-click safe download/install recommendations.
* **Tests:** Circular dependency resolution and compound range constraint tests.
* **Risks:** Incomplete manifest dependency declarations by third-party mod authors.
* **Acceptance Criteria:** Accurately isolates missing dependencies and orders mod loading topologically.

---

## Phase G — Asset Intelligence & Asset Explorer
* **Dependencies:** Phase A, Phase C.
* **Deliverables:**
  - Asset Explorer UI allowing users to search any game asset (e.g. `Maps/FarmHouse`, `Data/Crops`).
  - Visual provenance hierarchy (Vanilla -> Mod A -> Mod B override).
  - 26 canonical category badges and sub-tile bounding box previews.
* **Tests:** Multi-mod provenance chain resolution tests across 10,000 asset paths.
* **Risks:** Complex tokenized Content Patcher dynamic conditions.
* **Acceptance Criteria:** Accurately identifies which mod has the final active render override on any asset.

---

## Phase H — Conflict Center & Conflict Isolation
* **Dependencies:** Phase G.
* **Deliverables:**
  - Dedicated Conflict Center UI organizing conflicts into 10 distinct severity tiers.
  - Evidence cards detailing exact coordinates, bounding boxes, and SMAPI logs.
  - "Why is this Broken?" guided diagnostic wizard for non-technical users.
  - Automated candidate pruning and logarithmic bisection testing.
* **Tests:** Automated conflict isolation tests reproducing Mod B + Mod C collisions.
* **Risks:** False positives on harmless coexisting mods.
* **Acceptance Criteria:** Zero false blanket conflict flags on independent additions.

---

## Phase I — Sandbox Testing Environment
* **Dependencies:** Phase A, Phase E.
* **Deliverables:**
  - Ephemeral sandbox instance launcher on Disk D.
  - Save Game Protection Shield strictly blocking real player saves and Disk C paths.
  - Synthetic save generator with automated test farm state.
* **Tests:** Security assertion tests verifying real save directories are write-protected.
* **Risks:** Sandbox directory pollution upon crash.
* **Acceptance Criteria:** Automated reaper purges orphaned sandbox directories on application start.

---

## Phase J — Runtime Game Testing & SMAPI Telemetry
* **Dependencies:** Phase I.
* **Deliverables:**
  - Headless SMAPI launcher with process watchdog timeout and crash detection.
  - SMAPI log parser extracting stack traces, missing assets, and initialization exceptions.
  - Epistemic separation: "No SMAPI error" != "Visual output correct".
* **Tests:** Simulated crash, missing asset, and timeout tests.
* **Risks:** Operating system display server requirements for MonoGame.
* **Acceptance Criteria:** Captures and catalogs C# exceptions without freezing the desktop UI.

---

## Phase K — Objective Visual QA & Anomaly Engine
* **Dependencies:** Phase J.
* **Deliverables:**
  - Pure binary and perceptual image anomaly detector.
  - Magenta (#FF00FF) placeholder detection, grid dimension checks, and alpha void detection.
  - Four-tier classification: EXPECTED, DETECTED, ANOMALY, UNKNOWN.
  - Dedicated human review feedback loop ("Looks correct" / "This is broken").
* **Tests:** Unit tests with synthetic corrupted sprites, blank textures, and dimension mismatches.
* **Risks:** Subjective aesthetic variations.
* **Acceptance Criteria:** Never asks subjective AI prompts; detects objective visual defects with >= 90% confidence.

---

## Phase L — AI Assistant (Evidence-Grounded)
* **Dependencies:** Phases C through K.
* **Deliverables:**
  - Dedicated desktop assistant panel answering the 11 core modding questions.
  - Grounded RAG architecture with KNOWN, INFERRED, UNKNOWN epistemic tagging.
  - Natural language translation of technical ASTs, coordinates, and error codes.
  - Non-destructive safe action recommendations with explicit confirmation prompts.
* **Tests:** Test suite asserting zero hallucination and strict citation of internal evidence.
* **Risks:** Over-confidence on ambiguous user descriptions.
* **Acceptance Criteria:** Every factual statement cites verifiable internal database or asset records.

---

## Phase M — External Integrations & Update Center
* **Dependencies:** Phase C.
* **Deliverables:**
  - Mod Update Center displaying current vs latest versions, breaking changes, and compatibility.
  - Nexus Mods and CurseForge official API client integration (OAuth / API keys; no web scraping).
  - Download queue manager with resume support and SHA-256 verification.
* **Tests:** Mock API client tests, rate-limiting handling, and checksum validation.
* **Risks:** Third-party API outages or rate limits.
* **Acceptance Criteria:** Safe, authorized downloading and updating with user confirmation.

---

## Phase N — Release, Packaging & Multi-Platform Desktop Delivery
* **Dependencies:** All previous phases.
* **Deliverables:**
  - Standalone desktop installer (.msi / setup.exe on Windows, AppImage on Linux, .dmg on macOS).
  - Auto-updater service for the mod manager application.
  - Complete user documentation, user guides, and troubleshooting walkthroughs.
* **Tests:** Clean installation and uninstallation on fresh virtual machines.
* **Risks:** Antivirus false positives on virtual hardlink creation.
* **Acceptance Criteria:** Seamless, one-click installer running out of the box with zero Python runtime prerequisites.
