# Application Architecture & Module Boundaries

## 1. Architectural Style: Clean / Hexagonal Architecture
The application follows a Ports-and-Adapters (Hexagonal) architecture to decouple the core business logic from external frameworks, filesystem quirks, database drivers, and presentation technologies.

```
                  ┌─────────────────────────────────────┐
                  │          Presentation Tier          │
                  │   (Desktop UI / CLI / Local Web)    │
                  └──────────────────┬──────────────────┘
                                     │
                                     ▼
                  ┌─────────────────────────────────────┐
                  │           Application Tier          │
                  │   (Workflows, Pipelines, Use Cases) │
                  └───────┬─────────────────────┬───────┘
                          │                     │
                          ▼                     ▼
┌───────────────────────────────────┐ ┌───────────────────────────────────┐
│         Core Domain Model         │ │        AI Intelligence Layer      │
│ (Entities, Graphs, Provenance,    │ │ (Evidence Interpreter, Intent     │
│  Collision Math, Testing Pyramid) │ │  Translator, Multi-Agent Dispatch)│
└─────────────────▲─────────────────┘ └─────────────────▲─────────────────┘
                  │                                     │
                  └──────────────────┬──────────────────┘
                                     │ Ports (Interfaces)
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                       Infrastructure Adapters                           │
│                                                                         │
│  [SQLite Storage]    [File System (Disk D)]   [Headless SMAPI Runner]   │
│  [Image CV Engine]   [Framework Adapters]     [Archive Unpacker]        │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Core Modules & Boundaries

The codebase is partitioned into nine strictly bounded modules:

### 2.1 `Core.Domain`
* **Contents**: Pure entities, value objects, domain exceptions, and business rules.
* **Dependencies**: None (zero third-party dependencies).
* **Key Types**: `ModId`, `AssetPath`, `BoundingBox`, `NormalizedManifest`, `DependencyGraph`, `ProvenanceChain`, `ConflictRecord`, `EvidenceRecord`.

### 2.2 `Engine.Forensics`
* **Contents**: Archive inspection, SHA-256 fingerprinting, PE binary IL inspection, Content Patcher AST parser, taxonomy classifier.
* **Responsibilities**: Turns raw archive buffers into validated `NormalizedModManifest` instances.

### 2.3 `Engine.Dependency`
* **Contents**: Semver solver, directed acyclic graph (DAG) builder, cycle detector (Tarjan's algorithm), topological sorter (Kahn's algorithm).
* **Responsibilities**: Validates that all required libraries exist and computes the load execution sequence.

### 2.4 `Engine.AssetProvenance`
* **Contents**: Virtual asset registry, 1.6 data dictionary path resolver, transformation pipeline compositor, layer stack generator.
* **Responsibilities**: Maintains the factual timeline of what mod modifies which asset.

### 2.5 `Engine.Conflict`
* **Contents**: 2D coordinate intersection solver, data key diffing, tile property validator, map warp collision detector.
* **Responsibilities**: Evaluates the asset provenance graph and dependency DAG to emit `ConflictReport` records.

### 2.6 `Engine.Sandbox`
* **Contents**: NTFS junction orchestrator on Disk D, process environment manager (`APPDATA` redirect), canary save validator, disposable test save injector.
* **Responsibilities**: Provisions and tears down isolated execution environments.

### 2.7 `Engine.TestHarness`
* **Contents**: Headless SMAPI process runner, real-time stdout/stderr log parser, in-game scenario bot controller, screenshot capture coordinator.
* **Responsibilities**: Executes Levels 6 and 7 of the testing pyramid.

### 2.8 `Engine.VisualQA`
* **Contents**: Computer vision perceptual diffing, SSIM calculator, `#FF00FF` missing texture checkerboard detector, 16x16 grid seam bleed analyzer.
* **Responsibilities**: Executes Level 8 of the testing pyramid.

### 2.9 `Engine.AI`
* **Contents**: Multi-agent orchestrator, tool calling contracts, prompt templates, structured evidence synthesizer, plain-language translation engine.
* **Responsibilities**: Interprets deterministic evidence and presents actionable guidance to the user.

---

## 3. Dependency Inversion & Communication
Modules never depend directly on concrete infrastructure classes. They communicate via explicit interfaces (Ports) registered in a centralized Dependency Injection (DI) container.

### Primary Domain Interfaces
```csharp
public interface IModForensicsEngine {
    Task<NormalizedModManifest> AnalyzeArchiveAsync(string archivePath, CancellationToken ct);
}

public interface IDependencyResolver {
    DependencyResolutionResult Resolve(IEnumerable<NormalizedModManifest> manifests);
}

public interface IAssetProvenanceEngine {
    Task<AssetProvenanceChain> BuildProvenanceAsync(string assetPath, IEnumerable<PatchAction> patches);
}

public interface IConflictDetector {
    IEnumerable<ConflictRecord> EvaluateConflicts(AssetProvenanceChain provenance);
}

public interface ISandboxManager {
    Task<ISandboxInstance> CreateSandboxAsync(SandboxConfig config, CancellationToken ct);
}

public interface IVisualQAEvaluator {
    VisualQAResult EvaluateScreenshot(string capturedImagePath, VisualSpec expectedSpec);
}
```
