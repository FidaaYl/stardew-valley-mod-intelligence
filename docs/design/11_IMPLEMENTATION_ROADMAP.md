# Master Engineering Implementation Roadmap

A disciplined, multi-phase engineering plan for building the complete application in subsequent phases:

---

## Phase 0: Technical Architecture Design (Current Phase - Completed)
* Complete specifications for all 20 required architectural areas.
* Master pipeline design (`MOD` -> `FORENSICS` -> `...` -> `REPORT`).
* Relational SQLite schema (`schemas/database-schema.sql`) on Disk D.
* Epistemic model and confidence scoring architecture.

---

## Phase 1: Storage Layer & Core Domain Types
* Implement SQLite database initialization script and connection pool in WAL mode on Disk D.
* Implement core domain models (`ModEntity`, `BoundingBox`, `PatchAction`, `EvidenceRecord`).
* Implement Content-Addressable Storage (CAS) backup vault.

---

## Phase 2: Deterministic Static Parsers & Graph Engines (Levels 1 to 5)
* Implement archive unzipper and SHA-256 fingerprinting pipeline.
* Implement Content Patcher JSON AST parser and manifest normalizer.
* Implement Kahn's algorithm DAG dependency resolver and semver solver.
* Implement Asset Provenance Graph builder and multi-tier conflict detection engine (implementing $R_A \cap R_B \neq \emptyset$).
* Implement configuration AST parser and GMCM bridge.

---

## Phase 3: Sandbox Isolation & Headless SMAPI Runner (Level 6)
* Implement NTFS junction/symlink sandbox orchestrator on Disk D.
* Implement process environment override (`APPDATA` redirect).
* Implement pre/post canary save checksum verifier.
* Implement headless SMAPI runner and real-time log streaming parser.

---

## Phase 4: Deterministic Gameplay Scenario Driver (Level 7)
* Implement in-game bot controller (C# SMAPI harness).
* Implement scenario execution engine (farmhouse navigation, crop growth cycles, furniture interaction).
* Implement automated frame buffer screenshot capture.

---

## Phase 5: Visual QA & Computer Vision Engine (Level 8)
* Implement OpenCV / Pillow image diffing pipeline.
* Implement missing texture checkerboard (`#FF00FF`) detector.
* Implement 16x16 grid seam bleed and seasonal desync analyzers.
* Implement SSIM metric calculator.

---

## Phase 6: Delta Debugging & Conflict Isolation Engine (Level 9)
* Implement automated binary bisection loop in sandbox for large collections.
* Implement minimal 2-mod reproduction pack exporter.

---

## Phase 7: AI Synthesis Layer & Modern UI
* Implement Integration Agent multi-modal evidence synthesis engine.
* Implement local desktop dashboard UI with side-by-side visual diff component.
