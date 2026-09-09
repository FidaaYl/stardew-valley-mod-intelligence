# UI Architecture & Presentation Layer

## 1. Desktop Application Architecture
The UI is architected as a modern desktop application (Tauri / Electron or Local Desktop Browser with FastAPI/WebSocket backend) running on Disk D:
* **Core Engine**: High-performance local backend service on Disk D.
* **Frontend Presentation**: Modern, responsive UI with zero generic AI tropes.
* **Inter-Process Communication**: Local WebSocket connection for real-time log streaming, progress updates, and scan events.

```
┌─────────────────────────────────────────────────────────────┐
│                       Presentation UI                       │
│  [Library Grid]  [Dependency Graph]  [Side-by-Side Diff]    │
│  [Conflict Map]  [Sandbox Console]   [AI Assistant Panel]   │
└──────────────────────────────┬──────────────────────────────┘
                               │ WebSocket (JSON RPC)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                 Local Desktop Backend Engine                │
│  (Orchestrator, SQLite Database, Sandbox Runner on Disk D)  │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. Core UI Views & Capabilities

### 2.1 Mod Library & Health Dashboard
* Overview of active collection (100–500+ mods).
* Real-time health indicators across the 9 Testing Pyramid levels.
* Instant search and filtering by taxonomy categories (furniture, crops, UI, farmhouse, etc.).

### 2.2 Visual Diff Viewer (Perceptual QA)
* Side-by-side comparison of baseline vanilla asset vs modded rendered state.
* Heatmap overlay highlighting pixel differences and missing texture checkerboards.
* Slider control for inspecting 16x16 grid alignment.

### 2.3 Interactive Conflict Resolution Matrix
* Interactive graph visualization showing colliding mods.
* One-click remediation buttons (e.g. *"Set EnableBathhouseDoor: false in config"*, *"Reorder Load Priority"*).

### 2.4 AI Assistant Drawer
* Slide-out conversational panel powered by the Integration Agent.
* Answers questions: *"Why is my farmhouse bedroom missing?"*, *"What mod modified this wallpaper?"*.
* Cites clickable evidence records with file links.
