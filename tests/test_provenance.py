"""Tests for UPSEL run provenance manifests."""

from __future__ import annotations

import hashlib
from pathlib import Path
import tempfile
import unittest

from upsel.provenance import build_run_manifest


class ProvenanceTests(unittest.TestCase):
    def test_manifest_hashes_exact_model_and_result_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "model.json"
            model_bytes = b'{"city":"Test"}'
            model_path.write_bytes(model_bytes)
            result_text = '{"scenario":"test"}\n'
            manifest = build_run_manifest(
                model_path=model_path,
                command="evaluate",
                result_content=result_text,
                output_path=Path(directory) / "result.json",
                output_format="json",
                parameters={"format": "json"},
            )
        self.assertEqual(manifest["model"]["sha256"], hashlib.sha256(model_bytes).hexdigest())
        self.assertEqual(
            manifest["result"]["sha256"],
            hashlib.sha256(result_text.encode("utf-8")).hexdigest(),
        )
        self.assertEqual(manifest["result"]["destination"], "file")

    def test_manifest_does_not_expose_absolute_paths(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "private-model.json"
            model_path.write_text("{}", encoding="utf-8")
            manifest = build_run_manifest(
                model_path=model_path,
                command="sensitivity",
                result_content="{}",
                output_path=None,
                output_format="json",
                parameters={"iterations": 25, "seed": 7},
            )
        self.assertEqual(manifest["model"]["file_name"], "private-model.json")
        self.assertNotIn(directory, str(manifest))
        self.assertEqual(manifest["result"]["destination"], "stdout")

    def test_manifest_rejects_unsupported_commands(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            model_path = Path(directory) / "model.json"
            model_path.write_text("{}", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "command must be"):
                build_run_manifest(
                    model_path=model_path,
                    command="validate",
                    result_content="",
                    output_path=None,
                    output_format="json",
                    parameters={},
                )

    def test_manifest_requires_existing_regular_input(self) -> None:
        with self.assertRaisesRegex(ValueError, "regular file"):
            build_run_manifest(
                model_path=Path("not-a-real-upsel-model.json"),
                command="evaluate",
                result_content="",
                output_path=None,
                output_format="json",
                parameters={},
            )


if __name__ == "__main__":
    unittest.main()
