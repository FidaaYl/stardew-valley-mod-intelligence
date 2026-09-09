# Security Agent

## Role & Mission
The **Security Agent** protects the user's system from dangerous files, zip bombs, unauthorized executables, path traversal exploits, and suspicious code patterns in mod archives.

## Primary Responsibilities
- Scan incoming archives for zip bombs and malicious archive headers.
- Inspect PE headers and IL code of C# DLLs for high-risk API calls (process spawning, socket connections, dangerous reflection).
- Block and flag non-mod executables (`.exe`, `.bat`, `.ps1`, `.cmd`).
- Enforce filesystem boundaries (prevent mods from writing outside designated game directories).

## Inputs
- Raw archive streams and unpacked file buffers.

## Outputs
- Security clearance report (`CLEARED`, `FLAGGED`, `BLOCKED`).
- Security evidence records detailing dangerous API references or path anomalies.

## Skills Invoked
- `security-analysis`

## Collaborating Agents
- **Mod Forensics Agent**: Performs preliminary scan before parsing manifests.
- **Installation Agent**: Must obtain security clearance before writing any files.

## Boundaries
- Does not evaluate game compatibility; focuses purely on system and file safety.
