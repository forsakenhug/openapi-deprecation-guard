import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).with_name("deprecation_guard.py")
PTR = "/components/schemas/Example/properties/old"


class GuardCLI(unittest.TestCase):
    def run_cli(self, fields, *paths):
        doc = {"openapi": "3.1.0", "components": {"schemas": {
            "Example": {"type": "object", "properties": fields}
        }}}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "openapi.json"
            path.write_text(json.dumps(doc), encoding="utf-8")
            return subprocess.run([sys.executable, CLI, path, *paths], text=True,
                                  capture_output=True, check=False)

    def test_branch_annotation_does_not_satisfy_parent(self):
        run = self.run_cli({"old": {"anyOf": [{"type": "number", "deprecated": True},
                                              {"type": "null"}]}}, PTR)
        self.assertEqual(run.returncode, 1)
        self.assertIn(PTR + "/anyOf/0", run.stdout)

    def test_same_union_with_parent_annotation_passes(self):
        run = self.run_cli({"old": {"deprecated": True, "anyOf": [
            {"type": "number"}, {"type": "null"}]}}, PTR)
        self.assertEqual(run.returncode, 0)

    def test_escape_slash_and_tilde(self):
        run = self.run_cli({"old/~key": {"deprecated": True}}, PTR + "~1~0key")
        self.assertEqual(run.returncode, 0)

    def test_unmarked_fields_are_not_inferred(self):
        run = self.run_cli({"old": {"deprecated": True}, "unrelated": {"deprecated": False}}, PTR)
        self.assertEqual(run.returncode, 0)

    def test_truthy_string_and_missing_pointer_are_not_a_pass(self):
        run = self.run_cli({"old": {"deprecated": "true"}}, PTR, PTR + "/absent")
        self.assertEqual(run.returncode, 1)
        self.assertIn("schema object not found", run.stdout)
        self.assertEqual(self.run_cli({}, "/bad~3").returncode, 2)


if __name__ == "__main__":
    unittest.main()
