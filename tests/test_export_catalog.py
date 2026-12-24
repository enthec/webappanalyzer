import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from scripts.export_catalog import export_catalog


class CatalogExportTest(unittest.TestCase):
    def export(self, entries):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "e.json").write_text(json.dumps(entries), encoding="utf-8")
            return export_catalog(path)

    def test_legacy_shorthands_preserve_tags_on_the_existence_check(self):
        rule = r"form.login\;confidence:40"
        expected = {"form.login": {"exists": r"\;confidence:40"}}
        for shorthand in (rule, [rule], [rule, rule]):
            with self.subTest(shorthand=shorthand):
                self.assertEqual(self.export({"Example": {"dom": shorthand}})["Example"]["dom"], expected)

    def test_structured_rules_and_absent_fields_round_trip(self):
        entries = {"Example": {"dom": {"img": {"attributes": {"src": "example"}}}}, "Other": {}}
        self.assertEqual(self.export(entries), entries)

    def test_conflicting_tags_cannot_silently_replace_each_other(self):
        with self.assertRaisesRegex(ValueError, "Example: conflicting existence rules"):
            self.export({"Example": {"dom": ["form", r"form\;confidence:40"]}})
