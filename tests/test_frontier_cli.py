"""Command-line integration tests for the Pareto frontier report."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "sample_city.json"


class FrontierCliTests(unittest.TestCase):
    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "upsel", *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_frontier_command_emits_structured_json(self) -> None:
        result = self.run_cli("frontier", str(EXAMPLE))
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["analysis"], "pareto_cost_score_frontier")
        self.assertTrue(report["overall_frontier"])
        self.assertTrue(report["budget_feasible_frontier"])

    def test_frontier_command_writes_json_file(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "frontier.json"
            result = self.run_cli(
                "frontier", str(EXAMPLE), "--output", str(output)
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                json.loads(output.read_text(encoding="utf-8"))["analysis"],
                "pareto_cost_score_frontier",
            )

    def test_frontier_supports_run_provenance_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            manifest_path = Path(directory) / "frontier-run.json"
            result = self.run_cli(
                "frontier", str(EXAMPLE), "--manifest", str(manifest_path)
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["command"], "frontier")
            self.assertEqual(manifest["result"]["format"], "json")
            self.assertEqual(len(manifest["result"]["sha256"]), 64)

    def test_frontier_output_cannot_overwrite_input_model(self) -> None:
        result = self.run_cli("frontier", str(EXAMPLE), "--output", str(EXAMPLE))
        self.assertEqual(result.returncode, 2)
        self.assertIn("must not overwrite", result.stderr)


if __name__ == "__main__":
    unittest.main()
