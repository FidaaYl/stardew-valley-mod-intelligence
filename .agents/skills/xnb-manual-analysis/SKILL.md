---
name: xnb-manual-analysis
description: Analyzes legacy XNB mod files, extracts unpacked assets, hashes vanilla baselines, tracks file ownership, and prevents destructive overwriting.
---

# XNB & Manual Modification Analysis Skill (`xnb-manual-analysis`)

## Purpose & Scope
Manages legacy XNB files and direct game directory modifications. **Strict Rule: Never overwrite unknown user modifications without warning.**

## Analytical Procedures
1. **Vanilla Baseline Fingerprinting**:
   - Maintain a ledger of known SHA-256 hashes for pure vanilla Stardew Valley XNB assets across versions (1.5.6, 1.6.8, etc.).
2. **Hash Comparison**:
   - Compute hash of target file in game `Content/` directory.
   - If hash matches vanilla baseline: safe to back up and manage.
   - If hash differs: file has already been modified or replaced! Halt, alert user, and create snapshot before any action.
3. **Decompression & Disassembly**:
   - Utilize XNB unpacker tools in an isolated scratch directory to examine texture/data contents.
   - Extract `.png` and `.json` data to determine what visual/data elements are being modified.
4. **Ownership Ledger & Restoration**:
   - Record an immutable log entry in `schemas/asset-provenance-schema.json`.
   - Store unmodified baseline files in `D:\stardew-valley-mod-intelligence\.backups\vault\`.
   - Provide one-click deterministic rollback to pure vanilla files.
