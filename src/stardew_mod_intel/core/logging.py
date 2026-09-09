# -*- coding: utf-8 -*-
"""Structured JSON Lines logging system with console output."""
import os
import sys
import json
import logging
from datetime import datetime, timezone
from typing import Optional
from stardew_mod_intel.core.config import get_config

class JsonLinesFormatter(logging.Formatter):
    """Formats log records into machine-parseable JSON objects."""
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "line": record.lineno,
        }
        if hasattr(record, "correlation_id"):
            log_entry["correlationId"] = record.correlation_id
        if hasattr(record, "data") and isinstance(record.data, dict):
            log_entry["data"] = record.data
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_entry)

def configure_logging(log_file: Optional[str] = None, console_level: int = logging.INFO) -> None:
    """Initialize root logger with console and JSON Lines file handlers."""
    config = get_config()
    target_log_file = log_file or str(config.log_file_path)

    root_logger = logging.getLogger("stardew_mod_intel")
    root_logger.setLevel(logging.DEBUG)
    root_logger.handlers.clear()

    # Console Handler (Human-readable)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(console_level)
    console_formatter = logging.Formatter("[%(levelname)s] %(name)s: %(message)s")
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)

    # File Handler (JSON Lines on Disk D)
    os.makedirs(os.path.dirname(target_log_file), exist_ok=True)
    file_handler = logging.FileHandler(target_log_file, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(JsonLinesFormatter())
    root_logger.addHandler(file_handler)

def get_logger(name: str) -> logging.Logger:
    """Retrieve namespaced child logger."""
    return logging.getLogger(f"stardew_mod_intel.{name}")
