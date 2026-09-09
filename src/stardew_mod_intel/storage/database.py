# -*- coding: utf-8 -*-
"""SQLite connection manager and schema migration in WAL mode on Disk D."""
import sqlite3
import os
from pathlib import Path
from typing import Generator, Optional
from contextlib import contextmanager
from stardew_mod_intel.core.config import get_config
from stardew_mod_intel.core.errors import StorageError
from stardew_mod_intel.core.logging import get_logger

logger = get_logger("storage.database")

class DatabaseManager:
    """Manages SQLite database connections, WAL pragmas, and schema initialization."""
    def __init__(self, db_path: Optional[Path] = None):
        config = get_config()
        self.db_path = db_path or config.database_path
        config.validate_disk_d_path(self.db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize_schema()

    def get_connection(self) -> sqlite3.Connection:
        """Create connection with WAL mode and foreign keys enabled."""
        try:
            conn = sqlite3.connect(str(self.db_path), timeout=30.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode = WAL;")
            conn.execute("PRAGMA synchronous = NORMAL;")
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.execute("PRAGMA busy_timeout = 5000;")
            return conn
        except sqlite3.Error as e:
            raise StorageError(f"Failed to connect to SQLite database at '{self.db_path}': {e}")

    @contextmanager
    def transaction(self) -> Generator[sqlite3.Connection, None, None]:
        """Transactional context manager with automatic commit and rollback."""
        conn = self.get_connection()
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            logger.error(f"Transaction failed and was rolled back: {e}")
            raise StorageError(f"Database transaction error: {e}") from e
        finally:
            conn.close()

    def _initialize_schema(self) -> None:
        """Apply DDL schema from schemas/database-schema.sql if needed."""
        schema_path = get_config().base_dir / "schemas" / "database-schema.sql"
        if not schema_path.exists():
            raise StorageError(f"Schema file not found at '{schema_path}'")
        
        with open(schema_path, "r", encoding="utf-8") as f:
            ddl = f.read()

        with self.transaction() as conn:
            conn.executescript(ddl)
        logger.info(f"Database schema initialized successfully at '{self.db_path}'")

_DB_MANAGER: Optional[DatabaseManager] = None

def get_db_manager(db_path: Optional[Path] = None) -> DatabaseManager:
    global _DB_MANAGER
    if _DB_MANAGER is None or db_path is not None:
        _DB_MANAGER = DatabaseManager(db_path)
    return _DB_MANAGER
