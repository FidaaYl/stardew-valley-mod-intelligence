# -*- coding: utf-8 -*-
"""Comprehensive Semver version constraint parser and evaluator."""
import re
from typing import List, Callable
from stardew_mod_intel.models.common import Semver
from stardew_mod_intel.core.errors import ValidationError

class VersionConstraint:
    """Represents a semver constraint expression (e.g. '>= 1.6.0', '< 2.0.0', '>=1.5.0 <2.0.0', '*')."""

    def __init__(self, raw_expression: str):
        self.raw_expression = raw_expression.strip()
        self._predicates: List[Callable[[Semver], bool]] = []
        self._parse()

    def _parse(self):
        expr = self.raw_expression
        if expr in ("*", ""):
            self._predicates.append(lambda v: True)
            return

        # Normalize operators: glue operator to its version (e.g. '>= 1.6.0' -> '>=1.6.0')
        normalized = re.sub(r"([><=~!^]+)\s+", r"\1", expr)
        tokens = [t.strip() for t in re.split(r"[,\s]+", normalized) if t.strip()]
        for token in tokens:
            self._predicates.append(self._parse_token(token))

    def _parse_token(self, token: str) -> Callable[[Semver], bool]:
        if token == "*":
            return lambda v: True

        # Wildcard prefix matching like 1.6.* or 1.*
        if ".*" in token or token.endswith("*"):
            prefix = token.replace(".*", "").replace("*", "")
            parts = [int(p) for p in prefix.split(".") if p.isdigit()]
            return lambda v: (
                (len(parts) == 0 or v.major == parts[0]) and
                (len(parts) <= 1 or v.minor == parts[1])
            )

        match = re.match(r"^([><=~!^]*)([vV]?\d[\d\w\.\-\+]*)$", token)
        if not match:
            raise ValidationError(f"Invalid version constraint token: '{token}'")

        op, ver_str = match.groups()
        target_ver = Semver.parse(ver_str)

        if op in ("", "=", "=="):
            return lambda v, t=target_ver: v == t
        elif op == ">=":
            return lambda v, t=target_ver: v >= t
        elif op == ">":
            return lambda v, t=target_ver: v > t
        elif op == "<=":
            return lambda v, t=target_ver: v <= t
        elif op == "<":
            return lambda v, t=target_ver: v < t
        elif op == "!=":
            return lambda v, t=target_ver: v != t
        elif op == "^":
            # Compatible with version (same major, >= minor.patch)
            return lambda v, t=target_ver: (v.major == t.major and v >= t)
        elif op == "~":
            # Approximately equivalent (same major and minor, >= patch)
            return lambda v, t=target_ver: (v.major == t.major and v.minor == t.minor and v >= t)
        else:
            raise ValidationError(f"Unsupported comparison operator '{op}' in '{token}'")

    def is_satisfied_by(self, version: Semver) -> bool:
        """Evaluate if the provided Semver satisfies all predicates."""
        return all(predicate(version) for predicate in self._predicates)

    def __str__(self) -> str:
        return self.raw_expression
