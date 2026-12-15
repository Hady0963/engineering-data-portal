import re
import tempfile
import unittest
from pathlib import Path

from generate_docs import generate_component_docs
from main import load_components


class QualityReportTests(unittest.TestCase):
    def setUp(self):
        self.component = {
            "component_id": "CMP-001",
            "name": "Temperature sensor",
            "system": "Exhaust",
            "owner": "Demo Engineer A",
            "document_url": "https://docs.example.com/DOC-001",
            "last_reviewed": "2026-11-02",
        }

    def test_demo_totals_links_and_system_counts_match_component_statuses(self):
        source = Path(__file__).resolve().parent / "data" / "components.csv"
        components = load_components(source)
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            generate_component_docs(components, docs_dir)
            report_path = docs_dir / "quality" / "index.md"
            report = report_path.read_text(encoding="utf-8")
            for expected in (
                "| Component records | 20 |",
                "| Distinct nonempty IDs | 19 |",
                "| Validation findings | 4 |",
                "| Records needing review | 5 |",
                "| Records passing checks | 15 |",
                "| Records passing checks (%) | 75.0% |",
                "| Duplicate ID groups | 1 |",
                "| EGR | 5 | 1 | 4 |",
                "| Exhaust | 4 | 3 | 1 |",
                "| Cooling water | 5 | 5 | 0 |",
                "| Scavenge air | 6 | 6 | 0 |",
            ):
                self.assertIn(expected, report)
            for link in re.findall(r"\]\(([^)]+\.md)\)", report):
                self.assertTrue((report_path.parent / link).is_file(), link)
            self.assertIn("cmp-004-row-5.md", report)
            self.assertIn("cmp-004-row-16.md", report)
            overview = (docs_dir / "components" / "index.md").read_text(encoding="utf-8")
            self.assertEqual(overview.count("| Needs review |"), 5)
            self.assertEqual(overview.count("| Checks passed |"), 15)

    def test_clean_and_empty_data_refresh_the_report_without_stale_findings(self):
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            report_path = docs_dir / "quality" / "index.md"
            generate_component_docs([self.component], docs_dir)
            report = report_path.read_text(encoding="utf-8")
            self.assertIn("| Records needing review | 0 |", report)
            self.assertIn("| Records passing checks (%) | 100.0% |", report)
            self.assertIn("No validation findings.", report)
            generate_component_docs([], docs_dir)
            report = report_path.read_text(encoding="utf-8")
            self.assertIn("| Component records | 0 |", report)
            self.assertIn("| Records passing checks (%) | N/A (no records) |", report)
            self.assertIn("No component records are available.", report)
            self.assertNotIn("CMP-001", report)

    def test_multiple_findings_on_one_record_count_that_record_once(self):
        component = self.component.copy()
        component["owner"] = ""
        component["last_reviewed"] = "2026-02-30"
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            generate_component_docs([component], docs_dir)
            report = (docs_dir / "quality" / "index.md").read_text(encoding="utf-8")
            self.assertIn("| Validation findings | 2 |", report)
            self.assertIn("| Records needing review | 1 |", report)
            self.assertIn("| Records passing checks | 0 |", report)

    def test_three_duplicate_records_all_need_review_in_one_group(self):
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            generate_component_docs([self.component.copy() for _ in range(3)], docs_dir)
            report = (docs_dir / "quality" / "index.md").read_text(encoding="utf-8")
            self.assertIn("| Validation findings | 2 |", report)
            self.assertIn("| Records needing review | 3 |", report)
            self.assertIn("| Duplicate ID groups | 1 |", report)
            for row in (2, 3, 4):
                self.assertIn(f"cmp-001-row-{row}.md", report)

    def test_handwritten_report_is_preserved_and_does_not_update_other_pages(self):
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            generate_component_docs([self.component], docs_dir)
            component_path = docs_dir / "components" / "cmp-001.md"
            original_page = component_path.read_text(encoding="utf-8")
            report_path = docs_dir / "quality" / "index.md"
            report_path.write_text("Handwritten report", encoding="utf-8")
            revised = self.component.copy()
            revised["name"] = "Updated sensor"
            with self.assertRaisesRegex(ValueError, "handwritten file"):
                generate_component_docs([revised], docs_dir)
            self.assertEqual(report_path.read_text(encoding="utf-8"), "Handwritten report")
            self.assertEqual(component_path.read_text(encoding="utf-8"), original_page)


if __name__ == "__main__":
    unittest.main()
