# Dependency DAG & Conflict Graph Architecture

## 1. Global Dependency Directed Acyclic Graph (DAG)

### 1.1 Mathematical Formulation
The mod ecosystem is modeled as a directed graph:
$$G_{\text{dep}} = (V, E)$$
Where:
- $V = \{ m_1, m_2, \dots, m_n \}$ is the set of all installed mods.
- Directed edge $e = (u, v) \in E$ denotes that mod $u$ depends on mod $v$.
- Each edge carries a semver constraint predicate: $P_{u \rightarrow v}(\text{Version}(v)) \in \{\text{True}, \text{False}\}$.

### 1.2 Topological Sorting & Load Order (Kahn's Algorithm)
To ensure that dependencies load prior to dependants, the engine executes Kahn's algorithm:
1. Compute in-degree $d_{\text{in}}(v)$ for all $v \in V$.
2. Initialize queue $Q$ with all nodes where $d_{\text{in}}(v) = 0$.
3. While $Q$ is not empty:
   - Pop $u \leftarrow Q$, append $u$ to sorted list $L$.
   - For each edge $(u, v)$, decrement $d_{\text{in}}(v)$. If $d_{\text{in}}(v) == 0$, push $v \leftarrow Q$.
4. If $|L| < |V|$, a **circular dependency cycle** exists! The engine flags all nodes in the cycle using Tarjan's strongly connected components algorithm.

---

## 2. Multi-Tier Conflict Graph

### 2.1 Bipartite Conflict Graph
The conflict engine constructs a bipartite hypergraph connecting **Active Mods** to **Target Assets**:
$$G_{\text{conflict}} = (M, A, E_{\text{patch}})$$
Where edge $(m, a)$ indicates that mod $m$ mutates asset $a$.

```
[Mod A: Farmhouse Overhaul] ───┐
                               ├──> [Asset: Maps/FarmHouse] (Collision!)
[Mod B: Rustic Interiors]   ───┘

[Mod C: New Vegetable Pack] ───┐
                               ├──> [Asset: Data/Crops] (Cooperative Edit)
[Mod D: Fruit Tree Expansion]──┘
```

---

## 3. Deterministic Collision Formulas

### 3.1 Exclusive Loader Collision
Content Patcher strictly forbids multiple mods from executing a `Load` action on the same asset:
$$\text{Collision}_{\text{Load}}(m_1, m_2, a) \iff \exists p_1 \in P(m_1, a), p_2 \in P(m_2, a) : p_1.\text{Op} = \text{Load} \land p_2.\text{Op} = \text{Load}$$
- **Severity**: `BLOCKING` (Guaranteed launch/load crash).

### 3.2 2D Sprite Bounding Box Overlap Collision
For two mods applying `EditImage` to texture $a$ with rectangles $R_1 = [x_1, y_1, w_1, h_1]$ and $R_2 = [x_2, y_2, w_2, h_2]$ under overlapping conditions:
$$\text{Collision}_{\text{Sprite}}(R_1, R_2) \iff \max(x_1, x_2) < \min(x_1 + w_1, x_2 + w_2) \land \max(y_1, y_2) < \min(y_1 + h_1, y_2 + h_2)$$
- **Severity**: `VISUAL_GLITCH` or `COSMETIC_OVERRIDE` (The mod with higher load priority silently overwrites the lower mod's pixels).

### 3.3 Data Key Collision (1.6 Dictionaries)
For two mods editing dictionary $D$:
$$\text{Collision}_{\text{Data}}(m_1, m_2, D) \iff \text{TargetKey}(m_1) == \text{TargetKey}(m_2) \land \text{Field}(m_1) == \text{Field}(m_2)$$
- If fields are disjoint (e.g. Mod 1 edits `Price`, Mod 2 edits `Description`), the patches **coexist cooperatively**.
- If fields collide, the subsequent patch overwrites the prior value.
