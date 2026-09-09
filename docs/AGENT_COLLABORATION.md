# Multi-Agent Collaboration & Orchestration Protocol

## 1. Division of Labor
The platform utilizes 16 specialized agents with strictly partitioned responsibilities:

| Agent | Domain Responsibility | Primary Inputs | Primary Outputs |
| :--- | :--- | :--- | :--- |
| **Integration Agent** | System Orchestrator & User Interface | User Commands, Agent Reports | User Action Plans, Master Reports |
| **Project Architect** | Architectural Guard & Schema Governor | Architecture Docs, Code/Specs | Conformance Audits |
| **Testing Agent** | Self-Testing & Regression Harness | Schemas, Synthetic Fixtures | System Test Metrics |
| **Security Agent** | Archive Safety & Binary Scanning | Mod Archives, Raw Streams | Clearance Reports |
| **Mod Forensics** | Static Extraction & Taxonomy | Archive/Directory Trees | Normalized Manifests |
| **Dependency Agent** | DAG & Version Matrix | Normalized Manifests | Topological Order, DAG Violations |
| **Asset Intelligence** | Granular Asset Tracking & Provenance | Content Patcher JSON, Textures | Asset Provenance Chains |
| **Conflict Agent** | Collision & Incompatibility Detection | Provenance Chains, DAGs | Conflict Reports |
| **Configuration Agent** | Config Parsing & User Intent Alignment | Config Schemas, User Posture | Config Presets, Explanations |
| **Installation Agent** | Transactional Deployment & Rollback | Validated Plans, Game Path | Execution Ledger, Backups |
| **XNB / Manual Agent** | Legacy & Pure Content Integrity | Vanilla Content Tree, Hashes | Vanilla Baseline Backups |
| **Sandbox Agent** | Isolated Test Instances on Disk D | Mod Subsets, Test Fixtures | Sandbox Run Handles |
| **Runtime QA Agent** | Headless SMAPI Execution & Logs | Sandbox Instances | Parsed Log Evidence |
| **Gameplay QA Agent** | In-Game Scenarios & Bot Driver | Scenario Specs, Disposable Saves | Gameplay Assertions, Screenshots |
| **Visual QA Agent** | Computer Vision & Perceptual Diffing | In-Game Screenshots, Baselines | Visual Ratings (PASS/FAIL) |
| **Conflict Isolation** | Delta Debugging & Minimal Bisection | Bug Reports, Candidate Pools | Minimal Conflicting Mod Pair |

---

## 2. Inter-Agent Communication Protocols

### Rule 1: Asynchronous Message Passing via Structured Schemas
Agents never exchange unvalidated raw text. All inter-agent data transfers must conform to the JSON Schemas in `schemas/`.

### Rule 2: Escalation to Conflict Isolation
When the **Runtime QA Agent** or **Visual QA Agent** detects an anomaly in a collection containing more than 5 mods, it does not attempt to guess the culprit. It signals the **Integration Agent**, which automatically dispatches the **Conflict Isolation Agent** to execute binary bisection.

### Rule 3: Human-in-the-Loop Escalation
Whenever a visual QA result is tagged `UNKNOWN` or `WARNING`, or an ambiguous conflict confidence drops below `0.85`, the **Integration Agent** halts the pipeline and presents the evidence directly to the human user for a final decision.
