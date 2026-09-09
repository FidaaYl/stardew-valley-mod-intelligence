# -*- coding: utf-8 -*-
"""Regex-based SMAPI log parser extracting runtime diagnostics and stack traces."""
import re
from typing import List, Tuple, Optional
from datetime import datetime, timezone
from stardew_mod_intel.runtime.types import RuntimeDiagnosticEvent

class SMAPILogParser:
    """Parses SMAPI-latest.txt log files into typed diagnostic events."""

    RE_LOG_LINE = re.compile(r"^\[(?P<time>\d{2}:\d{2}:\d{2})\s+(?P<level>[A-Z]+)\s*(?P<mod>[^\]]*)\]\s+(?P<msg>.*)$")
    RE_MISSING_ASSET = re.compile(r"(can't find file|missing file|file not found|invalid asset path|asset not found)[^'\"]*['\"](?P<path>[^'\"]+)['\"]", re.IGNORECASE)
    RE_MISSING_DEP = re.compile(r"requires '(?P<dep>[^']+)' which isn't installed", re.IGNORECASE)
    RE_INIT_FAIL = re.compile(r"(failed to initialize|error occurred in the overridden (Entry|Initialize)) mod '(?P<mod>[^']+)'", re.IGNORECASE)
    RE_EXCEPTION = re.compile(r"(System\.[a-zA-Z0-9_.]*Exception|NullReferenceException|AccessViolationException):\s*(?P<desc>.*)")

    @classmethod
    def parse_log_text(cls, log_text: str) -> List[RuntimeDiagnosticEvent]:
        events: List[RuntimeDiagnosticEvent] = []
        lines = log_text.splitlines()
        current_event: Optional[RuntimeDiagnosticEvent] = None
        stack_trace_lines: List[str] = []

        for line in lines:
            line_str = line.strip()
            match = cls.RE_LOG_LINE.match(line_str)
            if match:
                # If we had a previous event accumulating stack traces, flush it
                if current_event and stack_trace_lines:
                    current_event.stack_trace = "\n".join(stack_trace_lines)
                    stack_trace_lines = []

                t_str = match.group("time")
                lvl = match.group("level")
                mod = match.group("mod").strip() or None
                msg = match.group("msg")

                cat = "INFO"
                if lvl in ("ERROR", "FATAL"):
                    cat = "CRASH" if "fatal" in msg.lower() or "crash" in msg.lower() else "EXCEPTION"

                # Check missing asset
                asset_m = cls.RE_MISSING_ASSET.search(msg)
                if asset_m:
                    cat = "MISSING_ASSET"

                # Check missing dependency
                dep_m = cls.RE_MISSING_DEP.search(msg)
                if dep_m:
                    cat = "MISSING_DEPENDENCY"

                # Check mod initialization failure
                init_m = cls.RE_INIT_FAIL.search(msg)
                if init_m:
                    cat = "INIT_FAILURE"

                # Check save loading
                if "save" in msg.lower():
                    cat = "SAVE_LOAD"

                current_event = RuntimeDiagnosticEvent(
                    timestamp=t_str,
                    level=lvl,
                    category=cat,
                    message=msg,
                    mod_id=mod
                )
                events.append(current_event)

            elif line_str.startswith("at ") or "Exception" in line_str or line_str.startswith("--- End of inner exception"):
                if current_event:
                    stack_trace_lines.append(line_str)

        if current_event and stack_trace_lines:
            current_event.stack_trace = "\n".join(stack_trace_lines)

        return events
