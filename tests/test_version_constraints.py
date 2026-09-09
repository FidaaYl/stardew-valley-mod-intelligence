# -*- coding: utf-8 -*-
import unittest
from stardew_mod_intel.models.common import Semver
from stardew_mod_intel.dependency.version_constraint import VersionConstraint
from stardew_mod_intel.core.errors import ValidationError

class TestVersionConstraints(unittest.TestCase):
    def test_exact_version_match(self):
        vc = VersionConstraint("1.6.8")
        self.assertTrue(vc.is_satisfied_by(Semver(1, 6, 8)))
        self.assertFalse(vc.is_satisfied_by(Semver(1, 6, 9)))
        self.assertFalse(vc.is_satisfied_by(Semver(1, 5, 0)))

    def test_greater_than_or_equal(self):
        vc = VersionConstraint(">= 1.6.0")
        self.assertTrue(vc.is_satisfied_by(Semver(1, 6, 0)))
        self.assertTrue(vc.is_satisfied_by(Semver(1, 6, 8)))
        self.assertTrue(vc.is_satisfied_by(Semver(2, 0, 0)))
        self.assertFalse(vc.is_satisfied_by(Semver(1, 5, 6)))

    def test_less_than(self):
        vc = VersionConstraint("< 2.0.0")
        self.assertTrue(vc.is_satisfied_by(Semver(1, 6, 8)))
        self.assertFalse(vc.is_satisfied_by(Semver(2, 0, 0)))
        self.assertFalse(vc.is_satisfied_by(Semver(2, 1, 0)))

    def test_compound_range(self):
        vc = VersionConstraint(">= 1.5.0 < 2.0.0")
        self.assertTrue(vc.is_satisfied_by(Semver(1, 5, 0)))
        self.assertTrue(vc.is_satisfied_by(Semver(1, 6, 8)))
        self.assertFalse(vc.is_satisfied_by(Semver(1, 4, 9)))
        self.assertFalse(vc.is_satisfied_by(Semver(2, 0, 0)))

    def test_wildcard(self):
        vc1 = VersionConstraint("*")
        self.assertTrue(vc1.is_satisfied_by(Semver(99, 0, 0)))

        vc2 = VersionConstraint("1.6.*")
        self.assertTrue(vc2.is_satisfied_by(Semver(1, 6, 0)))
        self.assertTrue(vc2.is_satisfied_by(Semver(1, 6, 14)))
        self.assertFalse(vc2.is_satisfied_by(Semver(1, 5, 6)))

    def test_invalid_constraint_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            VersionConstraint("invalid_operator_xyz")
