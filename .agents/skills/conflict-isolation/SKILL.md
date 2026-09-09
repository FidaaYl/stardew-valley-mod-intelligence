---
name: conflict-isolation
description: Binary search and delta debugging algorithm to isolate conflicting mod interactions in large collections.
---

# Conflict Isolation Skill (`conflict-isolation`)

## Purpose & Scope
Pinpoints the exact pair or subset of conflicting mods within massive collections (e.g., 200–500 mods).

## Delta Debugging (Bisection) Algorithm
```
[Full Mod Collection (N = 287 mods)]
                    │
           Filter Candidate Pool
 (mods modifying affected asset: M = 24 mods)
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
   [Subset A: 12 mods]     [Subset B: 12 mods]
   (Sandbox Test Run)      (Sandbox Test Run)
        │
   (Fails on A)
        │
        ┌───────────┴───────────┐
        ▼                       ▼
   [Subset A1: 6 mods]     [Subset A2: 6 mods]
        │
   (Iterate to minimal 2-mod collision)
        ▼
   [Mod X (Priority 50) collides with Mod Y (Priority 50)]
```

## Strategy
1. **Narrow Candidate Pool**: Use `asset-provenance` to eliminate mods that do not touch the affected game systems or assets.
2. **Execute Binary Bisection**: Split candidate pool into subsets, run sandbox tests, and narrow down the faulting subset.
3. **Minimal Interaction Verification**: Run the baseline game + ONLY the isolated conflicting pair to confirm reproducibility.
4. **Emit Root Cause Report**: Output exact reason for collision (e.g., duplicate load token or overlapping tile warp).
