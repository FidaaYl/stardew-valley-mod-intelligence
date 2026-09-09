# Plugin & Framework Extensibility Architecture

## 1. Extensibility Philosophy
Stardew Valley modding continually invents new frameworks (e.g. the historical evolution from PyTK $\rightarrow$ Content Patcher $\rightarrow$ Alternative Textures $\rightarrow$ Fashion Sense).

**Strict Design Principle**: *Never hard-code framework logic into core analysis engines.*
All framework-specific behavior is encapsulated behind modular plugin interfaces.

---

## 2. Core Plugin Interfaces

### 2.1 `IModFrameworkAdapter`
Responsible for detecting, parsing, and extracting metadata from a specific framework:
```csharp
public interface IModFrameworkAdapter {
    string FrameworkId { get; }                  // e.g. "Pathoschild.ContentPatcher"
    string FrameworkName { get; }                // "Content Patcher"
    Semver MinimumSupportedGameVersion { get; }  // e.g. "1.6.0"

    bool CanHandle(UnpackedModContext context);
    Task<FrameworkMetadata> ParseMetadataAsync(UnpackedModContext context, CancellationToken ct);
    IEnumerable<DependencyRequirement> ExtractDependencies(UnpackedModContext context);
}
```

### 2.2 `IAssetAnalyzerPlugin`
Responsible for decomposing framework-specific asset instructions into canonical patch actions:
```csharp
public interface IAssetAnalyzerPlugin {
    string TargetFrameworkId { get; }

    Task<IEnumerable<PatchAction>> ExtractPatchActionsAsync(
        UnpackedModContext context, 
        CancellationToken ct
    );
}
```

### 2.3 `IInstallationStrategy`
Responsible for routing framework components to the filesystem:
```csharp
public interface IInstallationStrategy {
    bool Matches(NormalizedModManifest manifest);
    InstallationTarget ResolveDestination(string gameRootPath, NormalizedModManifest manifest);
}
```

---

## 3. Registering New Frameworks
When Stardew Valley introduces a new modding framework, support is added by registering a single assembly or class implementing the three interfaces above without modifying the core pipeline.
