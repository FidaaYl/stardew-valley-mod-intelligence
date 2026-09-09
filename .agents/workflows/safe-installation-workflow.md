# Safe Installation & Atomic Rollback Workflow

## Objective
Execute transactional, non-destructive mod installations with automatic backup, pre-flight dry runs, post-install verification, and instant rollback.

## Visual Pipeline
```
SCAN
  ↓
PLAN
  ↓
DRY RUN
  ↓
SHOW USER
  ↓
BACKUP
  ↓
APPLY
  ↓
VERIFY
  ↓
TEST
  ↓
COMMIT OR ROLLBACK
```

## Step-by-Step Procedure

### Step 1: Scan Target
- **Agent**: Security Agent & Mod Forensics Agent
- **Action**: Validate archive integrity, safety clearance, and extract manifests.

### Step 2: Formulate Installation Plan
- **Agent**: Installation Agent | **Skill**: `installation-analysis`
- **Action**: Determine exact destination paths (`Mods/`, `Content/`, root) and calculate file operations.

### Step 3: Dry Run Validation
- **Agent**: Installation Agent
- **Action**: Verify filesystem write permissions on Disk D, check for disk space, and detect existing files that would be replaced.

### Step 4: Present Plan to User
- **Agent**: Integration Agent
- **Action**: Display transparent installation summary: target directory, frameworks needed, files replaced, and rollback guarantee. Await user confirmation.

### Step 5: Immutable Snapshot & Backup
- **Agent**: Installation Agent & XNB/Manual Agent | **Skill**: `save-protection`
- **Action**: Create SHA-256 fingerprinted backup of any file scheduled to be overwritten or modified in the backup vault.

### Step 6: Apply File Operations
- **Agent**: Installation Agent
- **Action**: Write files in transactional sequence. Record each file creation in an active journal.

### Step 7: Verify Filesystem Integrity
- **Agent**: Installation Agent
- **Action**: Check SHA-256 hashes of written files against source archive hashes.
- **Gate**: If any hash mismatch occurs, initiate immediate rollback.

### Step 8: Smoke & Runtime Test
- **Agent**: Sandbox Agent & Runtime QA Agent | **Skills**: `sandbox-testing`, `runtime-testing`
- **Action**: Execute quick headless boot test in sandbox to ensure SMAPI loads the new mod.

### Step 9: Commit or Rollback
- **Agent**: Installation Agent
- **Action**:
  - If all checks pass: Commit transaction and update mod database.
  - If verification or smoke test fails: Rollback all written files, restore backed-up files, and notify user.
