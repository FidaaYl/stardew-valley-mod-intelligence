---
name: documentation-analysis
description: Extracts structured compatibility notes, installation instructions, and known issues from READMEs, changelogs, and Nexus descriptions.
---

# Documentation Analysis Skill (`documentation-analysis`)

## Purpose & Scope
Extracts essential knowledge from human-written documentation, eliminating the need for users to read thousands of lines of documentation.

## Extraction Targets
- **Installation Warnings**: Special prerequisites (e.g. "Must install PyTK 1.23+ before running").
- **Known Incompatibilities**: Specific mod names or IDs flagged by author as incompatible.
- **Recommended Companion Mods**: Complementary mods suggested for optimal experience.
- **Changelogs**: Notable changes, breaking updates, and migration steps.
- **Config Instructions**: Documentation explaining obscure configuration flags.

## Epistemic Tagging
Extracted claims are classified as `INFERRED` or `KNOWN` documentation statements, awaiting runtime/static verification.
