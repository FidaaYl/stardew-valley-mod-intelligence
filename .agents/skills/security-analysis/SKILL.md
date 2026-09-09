---
name: security-analysis
description: Inspects mod archives and compiled DLLs for security risks, untrusted network activity, obfuscation, and dangerous filesystem operations.
---

# Security Analysis Skill (`security-analysis`)

## Purpose & Scope
Protects the user's computer from malicious, dangerous, or compromised mod files. **Strict Rule: Never execute unknown files simply because they came from a mod archive.**

## Security Screening Protocols
1. **Archive Threat Scanning**:
   - Detect zip bombs (abnormally high compression ratios).
   - Detect path traversal attempts (e.g. `../../Windows/System32/evil.dll`).
2. **Binary Static Inspection**:
   - Scan PE headers of compiled `.dll` files.
   - Inspect disassembly/IL for high-risk APIs:
     - `Process.Start` (spawning external executables or command shells).
     - `WebClient`, `HttpClient`, or raw socket connections to unknown IP addresses.
     - Unsafe reflection or dynamic native code invocation (`VirtualAlloc`, `P/Invoke` to kernel32).
3. **Non-Standard Executables**:
   - Flag any archive containing `.exe`, `.bat`, `.cmd`, `.vbs`, or `.ps1` files.
   - Prevent automatic execution without explicit user consent.
