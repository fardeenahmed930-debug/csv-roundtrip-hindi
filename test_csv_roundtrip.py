from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from csv_roundtrip import compare


ROOT = Path(__file__).resolve().parent


class RoundtripTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.original = Path(scratch.name) / "original.csv"
        self.exported = Path(scratch.name) / "exported.csv"

    def compare_text(self, original, exported, id_column="id"):
        self.original.write_text(original, encoding="utf-8")
        self.exported.write_text(exported, encoding="utf-8")
        return compare(self.original, self.exported, id_column)

    def test_demo_flags_all_three_cells(self):
        report = compare(ROOT / "original.csv", ROOT / "exported.csv")
        self.assertEqual(report["changed_cells"], [
            {"record_id": "order-1", "column": "hindi", "before": "नमस्ते", "after": "??????"},
            {"record_id": "order-1", "column": "postal_code", "before": "00123", "after": "123"},
            {"record_id": "order-1", "column": "delivery_date",
             "before": "2026-12-10", "after": "10/12/2026"},
        ])

    def test_reordered_rows_columns_and_quoted_commas(self):
        report = self.compare_text(
            '\ufeffkey,value\n01,"दिल्ली, भारत"\n02,hello\n',
            'value,key\nhello,02\n"दिल्ली, भारत",01\n',
            id_column="key",
        )
        self.assertFalse(any(report.values()))

    def test_duplicate_ids_are_invalid(self):
        with self.assertRaisesRegex(ValueError, "duplicate ID"):
            self.compare_text("id,value\na,1\n", "id,value\na,1\na,2\n")

    def test_changes_to_stable_ids_and_headers(self):
        report = self.compare_text("id,old\n001,a\n", "id,new\n1,a\n")
        self.assertEqual(report["removed_ids"], ["001"])
        self.assertEqual(report["added_ids"], ["1"])
        self.assertEqual(report["removed_columns"], ["old"])
        self.assertEqual(report["added_columns"], ["new"])

    def test_cli_exit_codes(self):
        for original, exported, status in [
            ("original.csv", "original.csv", 0),
            ("original.csv", "exported.csv", 1),
            ("original.csv", "missing.csv", 2),
        ]:
            with self.subTest(status=status):
                result = subprocess.run(
                    [sys.executable, "csv_roundtrip.py", original, exported],
                    cwd=ROOT, capture_output=True,
                )
                self.assertEqual(result.returncode, status)


if __name__ == "__main__":
    unittest.main()
