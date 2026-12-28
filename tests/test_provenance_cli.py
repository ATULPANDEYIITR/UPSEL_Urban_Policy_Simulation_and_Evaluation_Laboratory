"""CLI integration tests for writing run provenance manifests."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "sample_city.json"


class ProvenanceCliTests(unittest.TestCase):
    def run_cli(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "upsel", *arguments],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_evaluate_writes_manifest_for_file_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "result.json"
            manifest_path = Path(directory) / "run.json"
            result = self.run_cli(
                "evaluate", str(EXAMPLE), "--output", str(output),
                "--manifest", str(manifest_path),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["command"], "evaluate")
            self.assertEqual(manifest["result"]["destination"], "file")
            self.assertEqual(manifest["result"]["file_name"], "result.json")
            self.assertEqual(len(manifest["model"]["sha256"]), 64)
            self.assertEqual(len(manifest["result"]["sha256"]), 64)

    def test_sensitivity_writes_manifest_for_stdout_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            manifest_path = Path(directory) / "sensitivity-run.json"
            result = self.run_cli(
                "sensitivity", str(EXAMPLE), "--iterations", "15",
                "--seed", "5", "--manifest", str(manifest_path),
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["command"], "sensitivity")
            self.assertEqual(manifest["result"]["destination"], "stdout")
            self.assertEqual(manifest["parameters"]["iterations"], 15)
            self.assertEqual(manifest["parameters"]["seed"], 5)

    def test_manifest_cannot_overwrite_model_or_result(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "same.json"
            result = self.run_cli(
                "evaluate", str(EXAMPLE), "--output", str(output),
                "--manifest", str(output),
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("manifest path must be different", result.stderr)

        result = self.run_cli(
            "evaluate", str(EXAMPLE), "--manifest", str(EXAMPLE)
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("manifest path must not overwrite", result.stderr)


if __name__ == "__main__":
    unittest.main()
