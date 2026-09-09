# Testing Sandbox, Runtime Diagnostics & Visual QA Architecture

## 1. Sandbox Testing Architecture on Disk D
Testing unknown or conflicting mods must never compromise the user's actual game files or save states.

```
Host Game Folder (Read-Only)      Sandbox Staging (Disk D)
┌──────────────────────────┐      ┌─────────────────────────────────────────┐
│ Stardew Valley.exe       │────> │ [Junction] Stardew Valley.exe (Read-Only)│
│ Content/                 │────> │ [Junction] Content/ (Read-Only)          │
└──────────────────────────┘      ├─────────────────────────────────────────┤
                                  │ [Isolated] Mods/                        │
Real User Saves                   │   - Test Candidate Mods Only            │
┌──────────────────────────┐      ├─────────────────────────────────────────┤
│ %APPDATA%/StardewValley/ │ (X)  │ [Redirected Environment]                │
│   Saves/ (ZERO TOUCH)    │      │   APPDATA = D:\...\.sandbox\appdata   │
└──────────────────────────┘      │   LOCALAPPDATA = D:\...\localappdata    │
                                  ├─────────────────────────────────────────┤
                                  │ [Disposable Test Save]                  │
                                  │   TestFarm_Spring_Day1.xml              │
                                  └─────────────────────────────────────────┘
```

### 1.1 Process Environment Isolation (`APPDATA` Redirection)
Rogue or legacy C# mods may attempt direct filesystem access via `Environment.GetFolderPath(SpecialFolder.ApplicationData)`.
* **Mandatory Rule**: Every sandbox child process is launched with overridden environment variables:
  `APPDATA=D:\stardew-valley-mod-intelligence\.sandbox\runs\<runId>\appdata`
  `LOCALAPPDATA=D:\stardew-valley-mod-intelligence\.sandbox\runs\<runId>\localappdata`
* Any attempt by a mod to write to `%APPDATA%` is safely redirected into Disk D.

### 1.2 Canary Save Verification
Before launching any sandbox process, the engine computes SHA-256 hashes of all real user saves. Upon sandbox termination, hashes are re-verified. If any change is detected, an emergency alert is logged.

---

## 2. Runtime Diagnostics Model (Level 6)
* **Execution**: SMAPI is executed in headless test mode within the sandbox.
* **Log Streaming**: Standard output and error streams are captured in real-time.
* **Log Level Classification**:
  - `[TRACE]`: Internal diagnostic events.
  - `[DEBUG]`: Mod internal state transitions.
  - `[INFO]`: SMAPI loading sequence.
  - `[WARN]`: Deprecation warnings, non-fatal asset mismatches.
  - `[ERROR]`: Unhandled C# exceptions, Harmony patch failures, broken token references.
  - `[ALERT]`: Fatal crashes preventing game initialization.
* **Crucial Rule**: *Clean runtime logs do NOT equal compatibility; they merely permit progression to Level 7 (Gameplay) and Level 8 (Visual QA).*

---

## 3. Visual QA & Computer Vision Architecture (Level 8)
A game can launch with zero errors and still look completely broken.

```
[In-Game Bot Controller]
  - Warp to coordinate (FarmHouse: 9, 11)
  - Set camera zoom to 100%
  - Capture frame buffer
       │
       ▼ Uncompressed PNG
[Computer Vision Engine (OpenCV / Pillow)]
  ├── 1. Missing Texture Detector (#FF00FF / #000000 checkerboard)
  ├── 2. Solid Color Void Detector (solid cyan / white untextured bounds)
  ├── 3. Seam Bleed Analyzer (16x16 / 32x32 pixel alignment shifts)
  ├── 4. Seasonal Desync Analyzer (green foliage in winter snow)
  ├── 5. Spouse Room Anchor Verifier (detect void gaps at tile 29, 1)
  └── 6. Structural Similarity Metric (SSIM) against clean baseline
       │
       ▼
[Visual QA Result]
  - Status: PASS | WARNING | FAILURE | UNKNOWN
  - Confidence: 0.0 - 0.98 (Never 1.0)
  - Annotated Image Artifact on Disk D
```
