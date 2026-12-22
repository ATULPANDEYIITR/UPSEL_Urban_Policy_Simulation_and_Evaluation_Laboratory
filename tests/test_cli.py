"""End-to-end tests for the command-line interface."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "sample_city.json"


class CliTests(unittest.TestCase):
    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "upsel", *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_validate_command(self) -> None:
        result = self.run_cli("validate", str(EXAMPLE))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Valid policy model", result.stdout)

    def test_json_evaluation_to_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "results.json"
            result = self.run_cli("evaluate", str(EXAMPLE), "--output", str(output))
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(data["city"], "Illustrative City")
            self.assertEqual(len(data["scenarios"]), 4)

    def test_csv_output(self) -> None:
        result = self.run_cli("evaluate", str(EXAMPLE), "--format", "csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.DictReader(result.stdout.splitlines()))
        self.assertEqual(len(rows), 4)
        self.assertIn("score_change", rows[0])

    def test_invalid_file_returns_nonzero_without_traceback(self) -> None:
        result = self.run_cli("validate", "missing-model.json")
        self.assertEqual(result.returncode, 2)
        self.assertIn("upsel: error:", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_evaluation_cannot_overwrite_input_model(self) -> None:
        result = self.run_cli("evaluate", str(EXAMPLE), "--output", str(EXAMPLE))
        self.assertEqual(result.returncode, 2)
        self.assertIn("must not overwrite", result.stderr)

    def test_duplicate_json_keys_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "duplicate.json"
            model_path.write_text('{"city":"A","city":"B"}', encoding="utf-8")
            result = self.run_cli("validate", str(model_path))
            self.assertEqual(result.returncode, 2)
            self.assertIn("Duplicate JSON object key", result.stderr)


if __name__ == "__main__":
    unittest.main()
