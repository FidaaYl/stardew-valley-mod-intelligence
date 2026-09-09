# Phase 0 Architecture: Master Pipeline & Executive System Design

## 1. System Vision
The **Stardew Valley Mod Intelligence Platform** is an enterprise-grade mod manager, compatibility analyzer, isolated sandbox tester, and visual quality assurance system designed to manage large mod collections (100 to 500+ mods) reliably on **Disk D**.

Unlike traditional mod managers that only evaluate launch crashes, this platform operates on the core axiom:
> **"Game launches successfully" does NOT mean "mod setup is correct."**

A mod setup can boot cleanly with zero SMAPI errors and still suffer from missing textures, corrupted farmhouse interiors, overlapping crop icons, broken NPC pathfinding, or silent asset overwrites.

---

## 2. The Master Operational Pipeline

Every mod introduced into the system passes through a deterministic eleven-stage pipeline before being presented to the user:

```
┌──────────────┐
│   1. MOD     │ Archive file (.zip, .7z, .rar) or unpacked mod directory
└──────┬───────┘
       ▼
┌──────────────┐
│ 2. FORENSICS │ Unpack to isolated staging on Disk D, hash files (SHA-256),
└──────┬───────┘ scan PE binaries/Harmony hooks, screen security threats
       ▼
┌──────────────┐
│ 3. MANIFEST  │ Normalize metadata across SMAPI, CP, AT, FS, and legacy XNB;
└──────┬───────┘ map to 25-category taxonomy (furniture, crops, UI, etc.)
       ▼
┌──────────────┐
│4.DEPENDENCIES│ Build global DAG, resolve semver constraints, detect circular
└──────┬───────┘ loops, compute topological load orders, verify 1.6 compatibility
       ▼
┌──────────────┐
│  5. ASSETS   │ Parse granular patch operations (Load, EditImage bounds,
└──────┬───────┘ EditData keys, TextOperations) against 1.6 data dictionaries
       ▼
┌──────────────┐
│6. PROVENANCE │ Construct the multi-mod transformation timeline for every touched
└──────┬───────┘ asset (Base -> Mod A -> Mod B -> Composite State)
       ▼
┌──────────────┐
│7. CONFLICTS  │ Execute deterministic collision formulas (exclusive Load collisions,
└──────┬───────┘ sprite bounding box intersections Ra ∩ Rb ≠ ∅, map warp clashes)
       ▼
┌──────────────┐
│8.INSTALL PLAN│ Formulate transactional deployment plan (Mods/, Content/, root),
└──────┬───────┘ verify space, snapshot overwritten files to CAS vault
       ▼
┌──────────────┐
│ 9. SANDBOX   │ Spin up isolated runtime instance on Disk D with read-only
└──────┬───────┘ junctions, APPDATA redirection, and disposable test save fixtures
       ▼
┌──────────────┐
│10.RUNTIME/QA │ Execute headless SMAPI run, stream/parse logs (TRACE to ALERT),
└──────┬───────┘ execute targeted in-game bot scenarios, capture frame buffers
       ▼
┌──────────────┐
│11.VISUAL QA  │ Run computer vision diffs (SSIM, missing texture #FF00FF detection,
└──────┬───────┘ grid seam bleeding, seasonal desync, spouse room alignment)
       ▼
┌──────────────┐
│  12. REPORT  │ Emit structured evidence (KNOWN/INFERRED/UNKNOWN), calculate
└──────────────┘ calibrated confidence, provide plain-language synthesis to user
```

---

## 3. Separation of Responsibilities

```
┌────────────────────────────────────────────────────────────┐
│                    DETERMINISTIC LAYER                     │
│  (Factual computation, parsing, math, graph algorithms)     │
│                                                            │
│  - Archive extraction & SHA-256 Content-Addressable Hashing│
│  - AST parsing of JSON, manifests, and C# PE IL metadata   │
│  - Semver graph resolution & Kahn's topological sort       │
│  - Sprite bounding box intersection math (Ra ∩ Rb ≠ ∅)     │
│  - SQLite 3 relational storage on Disk D                   │
│  - Sandbox process orchestration & APPDATA redirection     │
│  - Computer vision pixel analysis (SSIM, RGB thresholds)   │
└─────────────────────────────┬──────────────────────────────┘
                              │
                              ▼ Structured Evidence Records
┌────────────────────────────────────────────────────────────┐
│                    AI INTELLIGENCE LAYER                   │
│  (Synthesis, interpretation, reasoning, communication)     │
│                                                            │
│  - Plain-language translation of complex configuration keys│
│  - Natural language explanation of root-cause collisions   │
│  - User intent alignment ("Preserve vanilla" vs "Overhaul")│
│  - Ambiguous visual diff escalation & guided human triage  │
│  - Interactive, step-by-step remediation recommendations   │
└────────────────────────────────────────────────────────────┘
```

---

## 4. Epistemic Integrity: Tri-State Knowledge
No compatibility claim may be made without verifiable evidence. Every diagnostic statement must be classified as:
* **`KNOWN`**: Directly observed or deterministically proven (e.g. manifest dependency missing, logged stack trace, exact pixel coordinate collision).
* **`INFERRED`**: Logically deduced from known framework rules (e.g. two mods editing identical tile index in `Maps/Town`; inferred visual overlap).
* **`UNKNOWN`**: Insufficient data available to reach a factual conclusion.

### Crucial Mandate: No 100% Compatibility Claims
Because mod collections can exhibit emergent gameplay interactions under untested edge cases, the system **never claims 100% compatibility**. Quantitative confidence is capped at calibrated maximums (e.g. 95–98%) and explicitly qualified by the testing tiers completed.
