# AI Assistant & Evidence System Architecture

## 1. Role of AI: Interpretation Over Fabrication
The AI assistant functions as an **intelligence and synthesis layer over a real, deterministic analysis system**.

```
[Deterministic Engines]
  (Forensics, DAG, Provenance, Collision Math, Logs, CV Diffs)
             │
             ▼ Structured Evidence Records (JSON)
[AI Multi-Agent Dispatcher]
  ├── Integration Agent (Orchestration & Workflow Synthesis)
  ├── Configuration Agent (Plain-Language Setting Explanations)
  ├── Conflict Agent (Root-Cause Attribution & Trade-Off Analysis)
  └── Visual QA Agent (Ambiguity Triage & Human-in-the-Loop)
             │
             ▼
[User-Friendly Output]
  - Plain-language explanation of what went wrong and why.
  - Transparent evidence citations (EVD-YYYY-XXXX).
  - Concrete, interactive remediation actions.
```

---

## 2. Epistemic Model & Confidence Scoring

### 2.1 The Tri-State Epistemic Model
Every statement emitted by the system carries a mandatory classification:
* **`KNOWN`**: Factual truth backed by deterministic computation or direct observation (e.g. missing dependency in manifest, exit code 1 with logged exception, bounding box overlap).
* **`INFERRED`**: Logical deduction applying framework rules to known facts (e.g. two mods editing adjacent tiles on an NPC path; inferred walking obstruction).
* **`UNKNOWN`**: Insufficient data available to reach a conclusion. The system must openly state what is unknown.

### 2.2 Mathematical Confidence Scoring
Confidence $C \in [0.0, 1.0]$ is computed deterministically based on evidence tier:
$$C = w_{\text{static}} \cdot S_{\text{static}} + w_{\text{runtime}} \cdot S_{\text{runtime}} + w_{\text{visual}} \cdot S_{\text{visual}}$$
Where weights depend on the mod taxonomy (e.g. visual weight is higher for furniture/recolors, runtime weight is higher for C# gameplay mods).

### 2.3 Strict Prohibition: No 100% Compatibility Claims
Because open-ended sandbox testing cannot exhaustively explore all emergent game states across hundreds of seasons and weather permutations:
* **Rule**: Maximum confidence for compatibility is capped at **`0.98`**.
* The system never issues a blanket "100% Compatible" guarantee. It reports: *"Compatible across Tested Levels 1 through 8 with 96% confidence."*
