import re
import tempfile
import unittest
from pathlib import Path

from generate_docs import generate_component_docs
from main import load_components


class GenerateDocsTests(unittest.TestCase):
    def setUp(self):
        self.component = {
            "component_id": "CMP-001",
            "name": "Temperature sensor",
            "system": "Exhaust",
            "owner": "Demo Engineer A",
            "document_url": "https://docs.example.com/DOC-001",
            "last_reviewed": "2026-11-02",
        }

    def test_all_demo_records_have_linked_pages_and_duplicates_remain_separate(self):
        source = Path(__file__).resolve().parent / "data" / "components.csv"
        components = load_components(source)
        original = [component.copy() for component in components]
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            result = generate_component_docs(components, docs_dir)
            output = docs_dir / "components"
            self.assertEqual(result, {"records": 20, "pages": 20, "issues": 4})
            self.assertEqual(len(list(output.glob("*.md"))), 21)
            overview = (output / "index.md").read_text(encoding="utf-8")
            links = re.findall(r"\]\(([^/)]+\.md)\)", overview)
            self.assertEqual(len(links), 20)
            self.assertEqual(len(set(links)), 20)
            self.assertTrue(all((output / link).is_file() for link in links))
            first = (output / "cmp-004-row-5.md").read_text(encoding="utf-8")
            second = (output / "cmp-004-row-16.md").read_text(encoding="utf-8")
            self.assertIn("Pressure control valve", first)
            self.assertIn("Bypass valve", second)
            for page in (first, second):
                self.assertIn("Status: Needs review", page)
                self.assertIn("5, 16", page)
            self.assertIn("_Missing_", (output / "cmp-007.md").read_text(encoding="utf-8"))
            self.assertIn("2026-02-30", (output / "cmp-014.md").read_text(encoding="utf-8"))
        self.assertEqual(components, original)

    def test_rebuild_updates_pages_removes_only_stale_generated_files_and_preserves_notes(self):
        second = self.component.copy()
        second["component_id"] = "CMP-002"
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            generate_component_docs([self.component, second], docs_dir)
            output = docs_dir / "components"
            notes = output / "notes.md"
            notes.write_text("Handwritten notes", encoding="utf-8")
            revised = self.component.copy()
            revised["name"] = "Updated sensor"
            generate_component_docs([revised], docs_dir)
            self.assertIn("Updated sensor", (output / "cmp-001.md").read_text(encoding="utf-8"))
            self.assertFalse((output / "cmp-002.md").exists())
            self.assertEqual(notes.read_text(encoding="utf-8"), "Handwritten notes")

    def test_handwritten_page_with_colliding_name_is_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            output = docs_dir / "components"
            output.mkdir()
            page = output / "cmp-001.md"
            page.write_text("Handwritten component page", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "handwritten file"):
                generate_component_docs([self.component], docs_dir)
            self.assertEqual(page.read_text(encoding="utf-8"), "Handwritten component page")

    def test_invalid_ids_stay_inside_output_and_text_cannot_inject_markup(self):
        component = self.component.copy()
        component["component_id"] = "../../outside"
        component["name"] = '<script>alert("test")</script> | [link](https://example.com)'
        component["owner"] = "Engineer\nA"
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            generate_component_docs([component], docs_dir)
            output = docs_dir / "components"
            page = (output / "record-2.md").read_text(encoding="utf-8")
            self.assertNotIn("<script>", page)
            self.assertIn("&lt;script&gt;", page)
            self.assertIn("\\|", page)
            self.assertIn("\\[link\\]", page)
            self.assertIn("Engineer A", page)
            self.assertEqual(sorted(path.name for path in output.iterdir()), ["index.md", "record-2.md"])

    def test_empty_dataset_replaces_overview_and_removes_old_generated_pages(self):
        with tempfile.TemporaryDirectory() as directory:
            docs_dir = Path(directory)
            generate_component_docs([self.component], docs_dir)
            result = generate_component_docs([], docs_dir)
            self.assertEqual(result, {"records": 0, "pages": 0, "issues": 0})
            output = docs_dir / "components"
            self.assertEqual([path.name for path in output.iterdir()], ["index.md"])


if __name__ == "__main__":
    unittest.main()
