import csv
import tempfile
import unittest
from pathlib import Path

from main import load_components
from validation import REQUIRED_FIELDS, validate_components


class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.valid_component = {
            "component_id": "CMP-001",
            "name": "Temperature sensor",
            "system": "Exhaust",
            "owner": "Demo Engineer A",
            "document_url": "https://docs.example.com/DOC-001",
            "last_reviewed": "2026-11-02",
        }

    def test_valid_record_and_leap_day_are_accepted(self):
        component = self.valid_component.copy()
        component["last_reviewed"] = "2024-02-29"
        self.assertEqual(validate_components([component]), [])

    def test_all_required_fields_reject_empty_or_whitespace_values(self):
        for field in REQUIRED_FIELDS:
            for value in ("", "   ", None):
                with self.subTest(field=field, value=value):
                    component = self.valid_component.copy()
                    component[field] = value
                    issues = validate_components([component])
                    self.assertEqual(len(issues), 1)
                    self.assertEqual(issues[0]["field"], field)

    def test_duplicate_ids_report_the_later_row_and_reference_the_first(self):
        duplicate = self.valid_component.copy()
        duplicate["component_id"] = " CMP-001 "
        issues = validate_components([self.valid_component, duplicate])
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["row"], 3)
        self.assertIn("CSV row 2", issues[0]["message"])

    def test_impossible_and_nonstandard_dates_are_rejected(self):
        for value in ("2026-02-30", "2026-02-29", "20261102", "2026-W45-1"):
            with self.subTest(value=value):
                component = self.valid_component.copy()
                component["last_reviewed"] = value
                issues = validate_components([component])
                self.assertEqual(len(issues), 1)
                self.assertEqual(issues[0]["field"], "last_reviewed")

    def test_ids_must_use_the_documented_format(self):
        for value in ("CMP-1", "cmp-001", "CMP-0011", "CMP-ABC"):
            with self.subTest(value=value):
                component = self.valid_component.copy()
                component["component_id"] = value
                issues = validate_components([component])
                self.assertEqual(len(issues), 1)
                self.assertEqual(issues[0]["field"], "component_id")

    def test_urls_reject_unsafe_schemes_missing_hosts_and_spaces(self):
        for value in ("javascript:alert(1)", "https:///document", "https://bad host/doc", "https://["):
            with self.subTest(value=value):
                component = self.valid_component.copy()
                component["document_url"] = value
                issues = validate_components([component])
                self.assertEqual(len(issues), 1)
                self.assertEqual(issues[0]["field"], "document_url")

    def test_demo_dataset_reports_the_four_intentional_issues(self):
        path = Path(__file__).resolve().parent / "data" / "components.csv"
        components = load_components(path)
        original_values = [component.copy() for component in components]
        issues = validate_components(components)
        self.assertEqual(
            [(issue["row"], issue["field"]) for issue in issues],
            [(8, "owner"), (15, "last_reviewed"), (16, "component_id"), (19, "document_url")],
        )
        self.assertEqual(components, original_values)

    def test_loader_supports_bom_and_quoted_commas_and_rejects_bad_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "components.csv"
            component = self.valid_component.copy()
            component["name"] = "Sensor, inlet"
            with path.open("w", encoding="utf-8-sig", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=REQUIRED_FIELDS)
                writer.writeheader()
                writer.writerow(component)
            self.assertEqual(load_components(path), [component])
            path.write_text("wrong,header\nvalue,value\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "CSV header must be"):
                load_components(path)


if __name__ == "__main__":
    unittest.main()
