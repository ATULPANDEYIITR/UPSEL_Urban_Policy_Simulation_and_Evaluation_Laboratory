"""Command-line integration tests for weight sensitivity analysis."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "sample_city.json"


class SensitivityCliTests(unittest.TestCase):
    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "upsel", *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_sensitivity_command_emits_structured_json(self) -> None:
        result = self.run_cli(
            "sensitivity", str(EXAMPLE), "--iterations", "30", "--seed", "11"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["analysis"], "indicator_weight_sensitivity")
        self.assertEqual(payload["iterations"], 30)
        self.assertIn("baseline_recommendation_share", payload)

    def test_sensitivity_command_writes_json_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "sensitivity.json"
            result = self.run_cli(
                "sensitivity", str(EXAMPLE), "--iterations", "20",
                "--output", str(output),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["iterations"], 20)

    def test_sensitivity_rejects_invalid_iteration_count_without_traceback(self) -> None:
        result = self.run_cli(
            "sensitivity", str(EXAMPLE), "--iterations", "0"
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("iterations must be between", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_sensitivity_output_cannot_overwrite_input_model(self) -> None:
        result = self.run_cli(
            "sensitivity", str(EXAMPLE), "--output", str(EXAMPLE)
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("must not overwrite", result.stderr)


if __name__ == "__main__":
    unittest.main()
