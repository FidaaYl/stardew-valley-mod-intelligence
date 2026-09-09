---
name: dependency-analysis
description: Evaluates dependency graphs, version semver constraints, missing dependencies, circular dependencies, and load ordering across mods.
---

# Dependency Analysis Skill (`dependency-analysis`)

## Purpose & Scope
Builds a directed acyclic graph (DAG) of mod dependencies, resolving required, optional, and recommended relationships, while flagging missing or circular links.

## Analytical Engine

### 1. Dependency Graph Node Definition
For each mod $M_i$:
- Required: $\{ (D_j, \text{versionConstraint}) \}$
- Optional: $\{ (D_k, \text{versionConstraint}) \}$
- Incompatible: $\{ D_{incomp} \}$
- Load Priority / Order Hints: Before/After rules.

### 2. Validation Checks
- **Missing Required Dependencies**: A required $D_j$ is not found in the collection. Flagged as `BLOCKING` conflict.
- **Version Constraint Violations**: Installed version of $D_j$ is `< minimumVersion`. Flagged as `BLOCKING`.
- **Incompatible Coexistence**: Mod $A$ lists Mod $B$ in its `Incompatible` manifest field, or both claim mutual exclusivity.
- **Circular Dependencies**: Detect cycles ($A \rightarrow B \rightarrow C \rightarrow A$) using Tarjan's or Kahn's topological sort algorithm.
- **Duplicate Mod IDs**: Two distinct folders providing identical `UniqueID`.
- **Outdated Dependencies**: Check against known deprecation databases (e.g. PyTK in 1.6).

## Deterministic Output
Outputs a topological load order list and a dependency validation report citing exact `evidenceId` records for any violation.
