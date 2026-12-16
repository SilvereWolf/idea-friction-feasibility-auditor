import json
from pathlib import Path
import tempfile
import unittest

from scripts.render_report import validate, render

ROOT = Path(__file__).resolve().parents[1]
def fixture():
    return json.loads((ROOT / "examples/auditor-review.json").read_text())

class ReportTests(unittest.TestCase):
    def test_pdf_from_auditable_inputs(self):
        data = fixture()
        with tempfile.TemporaryDirectory() as out:
            pdf = Path(out) / "report.pdf"
            render(data, pdf)
            self.assertTrue(pdf.read_bytes().startswith(b"%PDF-"))
            self.assertGreater(pdf.stat().st_size, 3000)

    def test_dangling_citation_is_rejected(self):
        data = fixture()
        data["metrics"][0]["sources"] = ["E999"]
        with self.assertRaisesRegex(ValueError, "E999"):
            validate(data)

    def test_verified_claim_needs_a_source(self):
        data = fixture()
        data["claims"][0]["sources"] = []
        with self.assertRaisesRegex(ValueError, "needs"):
            validate(data)

    def test_unknown_is_not_a_measured_value(self):
        data = fixture()
        data["metrics"][0].update(status="unknown", value="100%")
        with self.assertRaisesRegex(ValueError, "Unknown"):
            validate(data)

    def test_unresolved_gate_cannot_proceed(self):
        data = fixture()
        data["verdict"] = "Proceed"
        with self.assertRaisesRegex(ValueError, "blocking"):
            validate(data)

    def test_malicious_or_uncheckable_links_rejected(self):
        for url in ["javascript:alert(1)", "https://u:secret@example.com", "https:///"]:
            with self.subTest(url=url):
                data = fixture()
                data["sources"][0]["url"] = url
                with self.assertRaises(ValueError):
                    validate(data)

    def test_counterevidence_cannot_cite_missing_source(self):
        data = fixture()
        data["claims"][0]["counter_sources"] = ["E404"]
        with self.assertRaisesRegex(ValueError, "E404"):
            validate(data)

    def test_no_overwrite(self):
        with tempfile.TemporaryDirectory() as out:
            pdf = Path(out) / "existing.pdf"
            pdf.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                render(fixture(), pdf)
            self.assertEqual(pdf.read_bytes(), b"keep")

if __name__ == "__main__":
    unittest.main()
