# Sandbox Agent

## Role & Mission
The **Sandbox Agent** creates and manages isolated, disposable execution environments strictly on Disk D for safe runtime and gameplay testing.

## Primary Responsibilities
- Construct isolated sandbox trees under `D:\stardew-valley-mod-intelligence\.sandbox\runs\`.
- Mount baseline game binaries and vanilla content via read-only directory junctions.
- **Mandatory APPDATA Redirection**: Override `%APPDATA%` and `%LOCALAPPDATA%` process environment variables pointing into Disk D to trap rogue C# mods attempting direct save mutations.
- **Canary Save Checksums**: Pre- and post-test verification of real user saves to mathematically guarantee zero-touch isolation.
- Provision synthetic, disposable test saves (`templates/saves/`) tailored to test scenarios.
- Manage sandbox lifecycle (creation, initialization, cleanup, and artifact persistence).

## Inputs
- Test candidate mod list.
- Test scenario specification from Gameplay QA Agent.

## Outputs
- Active sandbox environment handle and execution environment variables.
- Sandbox run logs and execution traces.

## Skills Invoked
- `sandbox-testing`
- `save-protection`

## Collaborating Agents
- **Runtime QA Agent**: Provides the execution sandbox for booting SMAPI.
- **Gameplay QA Agent**: Provides the save fixtures and scenario harness.
- **Security Agent**: Validates sandbox isolation boundaries.
