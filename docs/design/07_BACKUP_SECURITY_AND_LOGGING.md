# Backup, Security & Logging Architecture

## 1. Content-Addressable Storage (CAS) Backup Vault
All backups of modified game files, replaced XNB assets, and configuration snapshots reside in a dedicated CAS vault on Disk D:
`D:\stardew-valley-mod-intelligence\.backups\vault\`

### Storage Mechanism
* Each file is stored under its SHA-256 digest: `vault/ab/cd/abcd1234...bin`.
* A snapshot manifest documents the original relative path, timestamp, and triggering action.
* **Instant Rollback**: Restoring a backup simply copies the immutable blob from the CAS vault back to its target path.

---

## 2. Security Screening Architecture
Every mod archive is subjected to static security screening before any file is extracted or executed:

### 2.1 Archive Threat Mitigation
* **Zip Bomb Defense**: Inspect uncompressed size headers before unpacking. If compression ratio exceeds $100:1$ or total uncompressed size $> 5\text{ GB}$, extraction is halted.
* **Path Traversal Defense**: Check all archive entry names for directory traversal tokens (`../`, `..\`, absolute paths like `C:\`). All entries are strictly scoped inside staging.

### 2.2 PE Binary (C# DLL) Static Inspection
Before any `.dll` is executed in a sandbox:
* Read Portable Executable (PE) headers using an IL metadata reader.
* Scan for high-risk native APIs:
  - `System.Diagnostics.Process.Start` (Spawning subprocesses or shell scripts).
  - `System.Net.Sockets` / `HttpClient` (Unauthorized external network traffic).
  - `VirtualAlloc` / `Marshal.AllocHGlobal` / P-Invoke to `kernel32.dll`.
* Non-SMAPI executables (`.exe`, `.bat`, `.ps1`, `.vbs`) inside mod archives are quarantined and prevented from automatic execution.

---

## 3. Structured Logging Architecture
System logs are written in **JSON Lines format (`.jsonl`)** on Disk D:
`D:\stardew-valley-mod-intelligence\.logs\system.jsonl`

### Log Record Structure
```json
{
  "timestamp": "2026-09-03T02:30:00.123Z",
  "level": "INFO",
  "correlationId": "TXN-20260903-8821",
  "module": "Engine.AssetProvenance",
  "message": "Computed provenance chain for Maps/FarmHouse with 3 layers",
  "data": {
    "asset": "Maps/FarmHouse",
    "layerCount": 3,
    "compositeHash": "f4b2a8..."
  }
}
```
