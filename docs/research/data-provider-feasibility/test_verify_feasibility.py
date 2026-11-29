"""Mutation cases for the CP-0.4 research verifier."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest

from verify_feasibility import PACKAGE, PROTECTED, ROOT, verify


class FeasibilityVerificationTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        self.root = self.repo / PACKAGE
        shutil.copytree(ROOT, self.root, ignore=shutil.ignore_patterns("__pycache__"))
        for rel in PROTECTED | {"docs/engineering/PROGRESS.md"}:
            dest = self.repo / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT.parents[2] / rel, dest)

    def alter(self, path, old, new):
        before = path.read_text(encoding="utf-8")
        self.assertIn(old, before)
        path.write_text(before.replace(old, new, 1), encoding="utf-8")

    def rejects(self, message):
        with self.assertRaisesRegex(AssertionError, message):
            verify(self.root, self.repo)

    def test_baseline(self):
        with redirect_stdout(StringIO()):
            verify(self.root, self.repo)

    def test_fabricated_api_verification(self):
        self.alter(self.root / "PROVIDER_REGISTER.tsv", "Documentation only; endpoint not tested", "Public API response verified")
        self.rejects("Fabricated API verification")

    def test_missing_licensing_evidence(self):
        self.alter(self.root / "LICENSING_REGISTER.tsv", "\tE01\n", "\tE02\n")
        self.rejects("Missing licensing evidence")

    def test_unauthorized_provider_approval(self):
        self.alter(self.root / "PROVIDER_REGISTER.tsv", "Production approval pending", "Production approved")
        self.rejects("Unauthorized provider approval")

    def test_unknown_cost_as_zero(self):
        self.alter(self.root / "economics/COST_SCENARIOS.tsv", "\tUnknown\n", "\t0\n")
        self.rejects("Unknown cost treated as zero")

    def test_incorrect_cost_arithmetic(self):
        self.alter(self.root / "economics/COST_SCENARIOS.tsv", "\nlow\t100\t4\t", "\nlow\t101\t4\t")
        self.rejects("Cost arithmetic")

    def test_unsupported_geography(self):
        self.alter(self.root / "GEOGRAPHIC_COVERAGE.tsv", "X01 X02", "X03 X04")
        self.rejects("Unsupported geographic coverage")

    def test_missing_launch_mapping(self):
        self.alter(self.root / "LAUNCH_CAPABILITY_COVERAGE.tsv", "\nL01\t", "\nL00\t")
        self.rejects("Missing launch capability mapping")

    def test_unauthorized_requirement_change(self):
        self.alter(self.repo / "docs/product/REQUIREMENTS.md", "Search destinations", "Search hotels")
        self.rejects("Authoritative baseline differs")

    def test_unauthorized_checkpoint_transition(self):
        self.alter(self.repo / "docs/engineering/PROGRESS.md", "Current checkpoint status — In Progress", "Current checkpoint status — Accepted")
        self.rejects("Unauthorized checkpoint transition")

    def test_unit_conversion(self):
        self.alter(self.root / "economics/PRICING_SOURCES.tsv", "million tokens", "thousand tokens")
        self.rejects("Incorrect unit conversion")
