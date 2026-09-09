-- ============================================================================
-- Stardew Valley Mod Intelligence Platform: Relational Database Schema
-- Target Engine: SQLite 3 (WAL Mode, Foreign Keys Enforced)
-- Location on Disk D: D:\stardew-valley-mod-intelligence\.storage\library.db
-- ============================================================================

PRAGMA foreign_keys = ON;

-- ----------------------------------------------------------------------------
-- 1. Mod Entities & Manifests
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mods (
    mod_id INTEGER PRIMARY KEY AUTOINCREMENT,
    unique_id TEXT NOT NULL UNIQUE,              -- e.g. Pathoschild.ContentPatcher
    name TEXT NOT NULL,                         -- Display Name
    author TEXT NOT NULL,                       -- Author string
    version TEXT NOT NULL,                      -- Semver string (e.g. 1.29.0)
    installation_type TEXT NOT NULL,            -- SMAPI_STANDARD, CONTENT_PATCHER_PACK, etc.
    minimum_api_version TEXT,                   -- Minimum SMAPI version
    minimum_game_version TEXT,                  -- Minimum Stardew Valley version
    entry_dll TEXT,                             -- DLL name if compiled C# mod
    has_config INTEGER NOT NULL DEFAULT 0,      -- Boolean: 1 if config exists
    is_enabled INTEGER NOT NULL DEFAULT 1,      -- Boolean: 1 if active in loadout
    archive_hash TEXT,                          -- SHA-256 of original archive
    installed_path TEXT NOT NULL,               -- Relative path in library
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    updated_at TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_mods_unique_id ON mods(unique_id);
CREATE INDEX IF NOT EXISTS idx_mods_installation_type ON mods(installation_type);

-- Multi-label taxonomy categories
CREATE TABLE IF NOT EXISTS mod_categories (
    mod_id INTEGER NOT NULL,
    category TEXT NOT NULL,                     -- furniture, crops, ui, farmhouse, etc.
    PRIMARY KEY (mod_id, category),
    FOREIGN KEY (mod_id) REFERENCES mods(mod_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_mod_categories_cat ON mod_categories(category);

-- ----------------------------------------------------------------------------
-- 2. Dependencies & Relationships
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mod_dependencies (
    dependency_id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_mod_id INTEGER NOT NULL,
    target_unique_id TEXT NOT NULL,             -- UniqueID of required mod
    version_constraint TEXT,                    -- Semver range (e.g. >= 1.6.0)
    is_required INTEGER NOT NULL DEFAULT 1,     -- 1 = Required, 0 = Optional
    is_incompatible INTEGER NOT NULL DEFAULT 0, -- 1 = Marked incompatible
    FOREIGN KEY (source_mod_id) REFERENCES mods(mod_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_dep_source ON mod_dependencies(source_mod_id);
CREATE INDEX IF NOT EXISTS idx_dep_target ON mod_dependencies(target_unique_id);

-- ----------------------------------------------------------------------------
-- 3. File Inventory & Content-Addressable Hashes
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS mod_files (
    file_id INTEGER PRIMARY KEY AUTOINCREMENT,
    mod_id INTEGER NOT NULL,
    relative_path TEXT NOT NULL,                -- e.g. assets/furniture.png
    sha256 TEXT NOT NULL,                       -- Checksum of file content
    size_bytes INTEGER NOT NULL,
    mime_type TEXT,                             -- image/png, application/json, etc.
    FOREIGN KEY (mod_id) REFERENCES mods(mod_id) ON DELETE CASCADE,
    UNIQUE(mod_id, relative_path)
);

CREATE INDEX IF NOT EXISTS idx_files_mod ON mod_files(mod_id);
CREATE INDEX IF NOT EXISTS idx_files_hash ON mod_files(sha256);

-- ----------------------------------------------------------------------------
-- 4. Granular Game Assets & Patch Operations
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS game_assets (
    asset_id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_path TEXT NOT NULL UNIQUE,            -- e.g. Maps/FarmHouse, Data/Crops
    asset_type TEXT NOT NULL,                   -- TEXTURE, DATA_DICTIONARY, MAP, AUDIO
    vanilla_baseline_hash TEXT,                 -- SHA-256 of pure unmodded asset
    dimensions TEXT                             -- e.g. 512x512, 16x32 (for textures)
);

CREATE INDEX IF NOT EXISTS idx_asset_path ON game_assets(asset_path);

CREATE TABLE IF NOT EXISTS patch_actions (
    patch_id INTEGER PRIMARY KEY AUTOINCREMENT,
    mod_id INTEGER NOT NULL,
    asset_id INTEGER NOT NULL,
    operation_type TEXT NOT NULL,               -- Load, EditImage, EditData, Include, Patch
    priority_order INTEGER NOT NULL DEFAULT 100,-- Load order priority
    target_area_x INTEGER,                      -- Bounding box for EditImage
    target_area_y INTEGER,
    target_area_w INTEGER,
    target_area_h INTEGER,
    data_key TEXT,                              -- Target key for EditData
    conditions_json TEXT,                       -- JSON string of 'When' conditions
    FOREIGN KEY (mod_id) REFERENCES mods(mod_id) ON DELETE CASCADE,
    FOREIGN KEY (asset_id) REFERENCES game_assets(asset_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_patch_mod ON patch_actions(mod_id);
CREATE INDEX IF NOT EXISTS idx_patch_asset ON patch_actions(asset_id);
CREATE INDEX IF NOT EXISTS idx_patch_op ON patch_actions(operation_type);

-- ----------------------------------------------------------------------------
-- 5. Asset Provenance Chains (Timeline)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS asset_provenance_layers (
    layer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_id INTEGER NOT NULL,
    order_index INTEGER NOT NULL,
    mod_id INTEGER NOT NULL,
    patch_id INTEGER NOT NULL,
    resulting_sha256 TEXT,                      -- Computed hash of composite layer
    is_destructive_override INTEGER DEFAULT 0,  -- 1 if completely replaces prior edits
    FOREIGN KEY (asset_id) REFERENCES game_assets(asset_id) ON DELETE CASCADE,
    FOREIGN KEY (mod_id) REFERENCES mods(mod_id) ON DELETE CASCADE,
    FOREIGN KEY (patch_id) REFERENCES patch_actions(patch_id) ON DELETE CASCADE,
    UNIQUE(asset_id, order_index)
);

CREATE INDEX IF NOT EXISTS idx_provenance_asset ON asset_provenance_layers(asset_id);

-- ----------------------------------------------------------------------------
-- 6. Conflicts & Diagnosis
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS detected_conflicts (
    conflict_id INTEGER PRIMARY KEY AUTOINCREMENT,
    severity TEXT NOT NULL,                     -- BLOCKING, FUNCTIONAL_IMPACT, VISUAL_GLITCH
    conflict_type TEXT NOT NULL,                -- EXCLUSIVE_LOAD_COLLISION, SPRITE_OVERLAP, etc.
    primary_mod_id INTEGER NOT NULL,
    conflicting_mod_id INTEGER NOT NULL,
    asset_id INTEGER,
    details_json TEXT NOT NULL,                 -- Collision bounding box, overlapping keys
    status TEXT NOT NULL DEFAULT 'OPEN',        -- OPEN, RESOLVED, IGNORED
    resolution_action TEXT,                     -- CONFIG_TOGGLE, LOAD_REORDER, etc.
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (primary_mod_id) REFERENCES mods(mod_id) ON DELETE CASCADE,
    FOREIGN KEY (conflicting_mod_id) REFERENCES mods(mod_id) ON DELETE CASCADE,
    FOREIGN KEY (asset_id) REFERENCES game_assets(asset_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_conflict_mods ON detected_conflicts(primary_mod_id, conflicting_mod_id);

-- ----------------------------------------------------------------------------
-- 7. Testing, Runs & Evidence Store
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS test_runs (
    run_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_uuid TEXT NOT NULL UNIQUE,
    test_level TEXT NOT NULL,                   -- Level 6 (Runtime), Level 7 (Gameplay), Level 8 (Visual)
    sandbox_path TEXT NOT NULL,                 -- Path on Disk D
    exit_code INTEGER,
    duration_ms INTEGER,
    status TEXT NOT NULL,                       -- SUCCESS, FAILED, CRASHED, ANOMALY_DETECTED
    started_at TEXT NOT NULL DEFAULT (datetime('now')),
    finished_at TEXT
);

CREATE TABLE IF NOT EXISTS evidence_records (
    evidence_id TEXT PRIMARY KEY,               -- EVD-YYYY-XXXX
    run_id INTEGER,
    source TEXT NOT NULL,                       -- manifest_parser, conflict_detector, visual_qa_cv
    observation TEXT NOT NULL,
    test_level TEXT NOT NULL,
    epistemic_status TEXT NOT NULL,             -- KNOWN, INFERRED, UNKNOWN
    confidence REAL NOT NULL,                   -- 0.0 to 1.0 (never 1.0 for subjective visual)
    affected_asset TEXT,
    evidence_data_json TEXT,                    -- Structured AST diff, log slice, etc.
    screenshot_path TEXT,                       -- Path to image on Disk D
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    FOREIGN KEY (run_id) REFERENCES test_runs(run_id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_evidence_level ON evidence_records(test_level);
CREATE INDEX IF NOT EXISTS idx_evidence_status ON evidence_records(epistemic_status);

-- ----------------------------------------------------------------------------
-- 8. Backups & Rollback Journal
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS backup_snapshots (
    snapshot_id INTEGER PRIMARY KEY AUTOINCREMENT,
    snapshot_uuid TEXT NOT NULL UNIQUE,
    trigger_action TEXT NOT NULL,               -- PRE_INSTALL, PRE_UPDATE, MANUAL
    manifest_json TEXT NOT NULL,                -- Complete ledger of backed up files
    vault_storage_path TEXT NOT NULL,           -- Directory in .backups/vault/ on Disk D
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
