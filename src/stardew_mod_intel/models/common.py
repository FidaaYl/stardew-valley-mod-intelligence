# -*- coding: utf-8 -*-
"""Common value objects and primitive domain representations."""
from enum import Enum
from dataclasses import dataclass
from typing import Optional
from stardew_mod_intel.core.errors import ValidationError

class EpistemicStatus(str, Enum):
    """Strict tri-state knowledge classification."""
    KNOWN = "KNOWN"          # Directly observed or deterministically proven
    INFERRED = "INFERRED"    # Logically deduced from known rules and structures
    UNKNOWN = "UNKNOWN"      # Insufficient data to reach a conclusion

@dataclass(frozen=True)
class Semver:
    """Semantic versioning value object."""
    major: int
    minor: int
    patch: int
    prerelease: Optional[str] = None

    @classmethod
    def parse(cls, version_str: str) -> "Semver":
        raw = version_str.strip().lstrip("v")
        prerelease = None
        if "-" in raw:
            raw, prerelease = raw.split("-", 1)
        parts = raw.split(".")
        try:
            major = int(parts[0]) if len(parts) > 0 else 0
            minor = int(parts[1]) if len(parts) > 1 else 0
            patch = int(parts[2]) if len(parts) > 2 else 0
        except ValueError as e:
            raise ValidationError(f"Invalid semver string '{version_str}': {e}")
        return cls(major=major, minor=minor, patch=patch, prerelease=prerelease)

    def __str__(self) -> str:
        base = f"{self.major}.{self.minor}.{self.patch}"
        return f"{base}-{self.prerelease}" if self.prerelease else base

    def __lt__(self, other: "Semver") -> bool:
        if (self.major, self.minor, self.patch) != (other.major, other.minor, other.patch):
            return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)
        if self.prerelease is not None and other.prerelease is None:
            return True
        if self.prerelease is None and other.prerelease is not None:
            return False
        return (self.prerelease or "") < (other.prerelease or "")

    def __le__(self, other: "Semver") -> bool:
        return self == other or self < other

    def __gt__(self, other: "Semver") -> bool:
        return not (self <= other)

    def __ge__(self, other: "Semver") -> bool:
        return not (self < other)

@dataclass(frozen=True)
class BoundingBox:
    """2D rectangle bounding box on texture and map grids."""
    x: int
    y: int
    width: int
    height: int

    def __post_init__(self):
        if self.width <= 0 or self.height <= 0:
            raise ValidationError(f"BoundingBox dimensions must be positive, got {self.width}x{self.height}")

    def intersects(self, other: "BoundingBox") -> bool:
        """Deterministic 2D rectangle intersection formula: Ra ∩ Rb ≠ ∅"""
        return (
            max(self.x, other.x) < min(self.x + self.width, other.x + other.width) and
            max(self.y, other.y) < min(self.y + self.height, other.y + other.height)
        )

    def intersection_area(self, other: "BoundingBox") -> Optional["BoundingBox"]:
        """Compute the overlapping rectangle if intersection occurs."""
        if not self.intersects(other):
            return None
        ix = max(self.x, other.x)
        iy = max(self.y, other.y)
        iw = min(self.x + self.width, other.x + other.width) - ix
        ih = min(self.y + self.height, other.y + other.height) - iy
        return BoundingBox(x=ix, y=iy, width=iw, height=ih)
