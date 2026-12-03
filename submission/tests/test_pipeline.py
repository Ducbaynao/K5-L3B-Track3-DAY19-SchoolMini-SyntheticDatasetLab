"""Offline unit tests for Quân's adapter & evaluate regrade pipeline."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SUBMISSION_DIR = Path(__file__).resolve().parents[1]
if str(SUBMISSION_DIR) not in sys.path:
    sys.path.insert(0, str(SUBMISSION_DIR))

import adapter  # noqa: E402
import evaluate  # noqa: E402


class TestPipeline(unittest.TestCase):
    def test_adapter_uses_duc_environment_and_verifier(self) -> None:
        tasks = adapter.load_tasks(num_tasks=2, base_seed=3000, size=5, obstacle_prob=0.24)
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0]["env_source"], "submission/environment.py")
        verdict = adapter.verify_output(tasks[0]["grid"], '{"moves":"U"}', max_steps=tasks[0]["max_steps"])
        self.assertEqual(verdict["verifier_source"], "submission/verifier.py")
        self.assertIn("pass", verdict)

    def test_evaluate_separates_api_errors_from_verifier_fails(self) -> None:
        task = adapter.load_tasks(num_tasks=1, base_seed=3003, size=5, obstacle_prob=0.24)[0]
        rows = [
            {
                "run_id": "t-pass",
                "task_id": task["task_id"],
                "seed": task["seed"],
                "grid": task["grid"],
                "max_steps": 20,
                "raw_output": '{"moves": "URR"}',
                "api_error": None,
            },
            {
                "run_id": "t-fail",
                "task_id": task["task_id"],
                "seed": task["seed"],
                "grid": task["grid"],
                "max_steps": 20,
                "raw_output": '{"moves": "U"}',
                "api_error": None,
            },
            {
                "run_id": "t-err",
                "task_id": task["task_id"],
                "seed": task["seed"],
                "grid": task["grid"],
                "max_steps": 20,
                "raw_output": None,
                "api_error": "APITimeoutError: timed out",
            },
        ]
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            inp = tmp_path / "raw.jsonl"
            inp.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
            summary = evaluate.evaluate_file(inp, tmp_path / "out")
            self.assertEqual(summary["total_calls"], 3)
            self.assertEqual(summary["api_errors"], 1)
            self.assertEqual(summary["evaluated_outputs"], 2)
            self.assertEqual(summary["pass_count"], 1)
            self.assertEqual(summary["fail_count"], 1)
            self.assertEqual(summary["pass_rate"], 0.5)


if __name__ == "__main__":
    unittest.main()
