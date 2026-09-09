---
name: runtime-testing
description: Executes isolated SMAPI runtime launches, parsing console logs, unhandled exceptions, and missing asset warnings.
---

# Runtime Testing Skill (`runtime-testing`)

## Purpose & Scope
Validates that a mod setup actually boots and initializes without runtime errors. **Strict Rule: 'No errors' does NOT equal 'compatible' — this is Level 6 of the 9-level pyramid.**

## Runtime Monitoring Protocol
1. Launch SMAPI in headless/test mode within the sandbox environment.
2. Stream and capture console output in real-time.
3. Parse log lines according to SMAPI log levels:
   - `[TRACE]`: Trace diagnostic information.
   - `[DEBUG]`: Internal mod state.
   - `[INFO]`: Standard startup events.
   - `[WARN]`: Deprecation notices, non-fatal asset mismatches, performance warnings.
   - `[ERROR]`: Unhandled exceptions, missing content packs, failed Harmony patches, broken event scripts.
   - `[ALERT]`: Critical initialization failures.
4. Analyze stack traces:
   - Identify originating assembly from faulting frame.
   - Detect NullReferenceException in mod render loops or asset loaders.
5. Record structured evidence with log snippets and error codes.
