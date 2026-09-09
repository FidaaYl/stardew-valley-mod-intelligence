# AGENTS.md - Stardew Valley Mod Intelligence System Rules & Engineering Constitution

> **CORE PHILOSOPHY**:
> *"Build like a senior systems engineer and design like a senior game platform architect."*
> 
> **CRITICAL ARCHITECTURAL PRINCIPLE**:
> ```
> MOD FILES
>   ↓
> DETERMINISTIC FORENSICS
>   ↓
> STRUCTURED DATA
>   ↓
> DEPENDENCY & ASSET GRAPHS
>   ↓
> PROVENANCE
>   ↓
> CONFLICT & CONFIGURATION ENGINES
>   ↓
> SANDBOX & TEST HARNESS
>   ↓
> RUNTIME, GAMEPLAY & VISUAL QA
>   ↓
> STRUCTURED EVIDENCE
>   ↓
> AI INTERPRETATION
>   ↓
> USER-FRIENDLY RESULT
> ```
> AI is strictly an **intelligence layer over a verifiable, deterministic analysis system**. AI never hallucinates compatibility or makes guesses without evidence.

---

## 0. Fundamental Operational Constraints

### Storage & Filesystem Discipline (Disk D Only)
* **STRICT DISK ENFORCEMENT**: All project files, dependencies, logs, sandbox environments, temporary caches, and test fixtures **MUST RESIDE EXCLUSIVELY ON DISK D** (`D:\stardew-valley-mod-intelligence`).
* **NEVER WRITE PROJECT DATA TO DISK C**: Under no circumstances should project artifacts, test runs, virtual environments, or mod caches be stored on Disk C.

### Strict Separation of Responsibilities
* **Deterministic Code Responsibility**: Archive extraction, SHA-256 calculation, JSON/AST parsing, semver resolution, DAG topological sorting, coordinate bounding-box intersection ($R_A \cap R_B \neq \emptyset$), dictionary key diffing, headless game process management, log streaming, and SSIM computer vision pixel math.
* **AI Agent Responsibility**: Plain-language translation, intent reasoning, documentation extraction, multi-modal evidence synthesis, root-cause explanation, and interactive user recommendations.

### Project Phase Discipline
* **PHASE 1 SCOPE**: This phase is solely for creating the AI development environment: skills, agents, workflows, rules, documentation, schemas, and specifications.
* **NO APPLICATION IMPLEMENTATION YET**: Do not write mock application code, dummy runtimes, or pretend that incomplete systems are functional.

---

## 1. Central Engineering & Compatibility Rules

### Rule 1: Never Claim Compatibility Without Verifiable Evidence
No mod or collection of mods may be declared "compatible" based on heuristics, optimism, or lack of crash reports. Compatibility must be verified across the relevant layers of the Testing Pyramid (Static, Dependency, Asset, Conflict, Configuration, Runtime, Gameplay, Visual). Every compatibility assertion must cite specific evidence IDs.

### Rule 2: No Errors Does NOT Equal Compatible
A mod setup can launch cleanly, emit zero SMAPI console warnings, produce no stack traces, and **still be fundamentally broken** (e.g., invisible farmhouse doorways, overlapping tilesheets, silent asset overrides, broken crop icons, truncated dialogue, misaligned furniture sprites). Never equate an error-free log with functional or visual correctness.

### Rule 3: Do Not Conflate Shared Category with Conflict
Two mods do not conflict merely because they belong to the same category (e.g., two furniture mods, two crop mods, two dialogue expansions). Conflict requires an actual structural collision: identical asset injection keys, overlapping tile indices, identical character dialogue keys, or incompatible patch operations on the same target data.

### Rule 4: Track Actual Assets and Granular Operations
Asset analysis must track the exact file, dictionary entry, tilesheet coordinate, or data record being affected. High-level summaries ("modifies farm") are unacceptable for conflict resolution. Identify whether an operation is `Add`, `EditImage`, `EditData`, `Include`, `Load`, `Patch`, `Overlay`, or `Inject`. Support modern Stardew Valley 1.6 data dictionaries (`Data/Objects`, `Data/Crops`, `Data/Characters`, etc.).

### Rule 5: Prefer Deterministic Analysis Over AI Guessing
Wherever a deterministic parser, JSON Schema validator, AST walker, diff engine, or graph cycle detector can produce a factual result, deterministic code must execute first. AI must never attempt to mentally parse 5,000 lines of `content.json` when a deterministic validator can extract the exact patch targets.

### Rule 6: AI Interprets Evidence, It Does Not Invent Evidence
The role of AI is synthesis, plain-language translation, root-cause deduction from multi-modal signals (logs + perceptual diffs + asset provenance), and user recommendation. AI must cite specific evidence IDs for every conclusion.

### Rule 7: Strict Tri-State Epistemology: KNOWN vs INFERRED vs UNKNOWN
Every finding, compatibility rating, and diagnosis must explicitly declare its epistemic status:
* **`KNOWN`**: Backed by direct, deterministic, or observational evidence (e.g., explicit manifest dependency, parsed patch target, logged runtime exception, captured screenshot anomaly).
* **`INFERRED`**: Deduced logically by combining known facts with framework rules (e.g., Mod A edits tile index 42 of `Maps/spring_beach` and Mod B edits tile index 42 of the same asset; inferred visual collision).
* **`UNKNOWN`**: Insufficient data available to reach a conclusion. The system must openly state what is unknown rather than offering reassurance.

### Rule 8: Never Modify the User's Real Stardew Installation During Testing
All sandbox executions, test launches, asset extraction, and mod mutations must take place in an isolated sandbox staging directory on Disk D (`D:\stardew-valley-mod-intelligence\.sandbox\`). The user's real game files must be treated as strictly read-only.
- **Canary Save Check**: Compute pre/post SHA-256 digests of real user saves to verify zero-touch guarantee.
- **Process Environment Isolation**: Sandboxes must override `APPDATA` and `LOCALAPPDATA` to Disk D paths to trap rogue C# mods attempting direct save directory writes.

### Rule 9: Never Modify the User's Real Save During Testing
Real save files (`%APPDATA%\StardewValley\Saves`) must never be loaded into a destructive or automated testing session. Testing must use generated, deterministic, disposable test saves crafted for specific test scenarios (e.g., `TestFarm_Day1_Spring.xml`).

### Rule 10: Mandatory Backup Before Risky Operations
Before any file mutation, mod installation, uninstallation, configuration update, or legacy XNB replacement, an immutable, timestamped backup must be recorded in the backup vault with SHA-256 validation.

### Rule 11: Support Atomic Rollback
Every state transition must be transactional. If an installation, update, or patch chain fails at Step 7 of 10, the system must cleanly roll back Steps 1 through 6, restoring the exact previous state without orphan files.

### Rule 12: Respect User Preferences for Vanilla Content & GMCM
Support user preferences regarding vanilla replacement:
* Default posture: Protect vanilla assets from accidental overwriting.
* Configurable posture: Allow intentional replacement when the user explicitly requests it (e.g., "I want this mod to replace all vanilla trees and dialogue").
* Generic Mod Config Menu (GMCM): Parse GMCM definitions and Content Patcher `ConfigSchema` to discover options even before `config.json` is generated on disk.

### Rule 13: Never Silently Overwrite Unknown Files
If an unindexed, modified, or foreign file is encountered in the game directory, the system must halt, compute its hash, determine ownership, alert the user, and request instructions. Never overwrite a file silently.

### Rule 14: Acknowledge Limits of Automated Visual QA
Computer vision and perceptual diffing can detect missing textures, corrupted tilesheets, magenta fallback squares, seasonal desync, and sprite misalignment. However, subtle aesthetic preferences or intentional stylized distortions cannot always be determined automatically. When visual anomalies fall into ambiguous thresholds, flag as `UNKNOWN` or `WARNING` and request human review.

### Rule 15: When Uncertain, Explicitly Report Uncertainty
Do not offer false confidence. If confidence in a conflict or compatibility diagnosis is below 90%, present the confidence rating, list the missing pieces of evidence, and explain how the user or a test run can resolve the ambiguity.

### Rule 16: Build Extensible Abstractions for Future Modding Tech
Stardew Valley modding evolves (e.g., 1.5 -> 1.6 architecture, migration from PyTK to modern Content Patcher, introduction of Fashion Sense and Alternative Textures). All frameworks, parsers, and categorizers must be modular plugins implementing standardized interfaces (`IModFrameworkParser`, `IAssetAnalyzer`, `IInstallationMechanism`).
