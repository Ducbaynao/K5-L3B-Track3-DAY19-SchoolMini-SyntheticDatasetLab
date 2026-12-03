"""Run from repository root: python -m unittest discover -s submission/tests -v."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from environment import generate_task, solve_bfs
from verifier import verify


CASES_PATH = Path(__file__).resolve().with_name("verifier_cases.jsonl")
REPO_ROOT = Path(__file__).resolve().parents[2]


class VerifierTests(unittest.TestCase):
    def test_fixed_verifier_cases_from_jsonl(self):
        lines = CASES_PATH.read_text(encoding="utf-8").splitlines()
        self.assertGreater(len(lines), 0)
        for line_no, line in enumerate(lines, start=1):
            case = json.loads(line)
            with self.subTest(line=line_no, name=case["name"]):
                result = verify(case["grid"], case["raw_output"])
                self.assertEqual(result["pass"], case["expected_pass"])
                self.assertEqual(result["reason"], case["expected_reason"])

    def test_seed_19_generated_task_and_bfs_solution(self):
        task = generate_task(19)
        bfs_moves = solve_bfs(task["grid"])
        self.assertIsNotNone(bfs_moves)
        result = verify(task["grid"], json.dumps({"moves": bfs_moves}))
        self.assertEqual(result, {"pass": True, "reason": "valid_path"})

    def test_non_string_raw_output_fails_without_crashing(self):
        for bad_output in (None, 123, {"moves": "RR"}, ["RR"]):
            with self.subTest(raw_output=bad_output):
                result = verify(["S.G"], bad_output)
                self.assertEqual(result, {"pass": False, "reason": "raw_output_not_string"})

    def test_invalid_configuration_raises_value_error(self):
        for bad_grid in ([], ["SG", "."], ["SSG"], ["S?G"], ["..."], "SG"):
            with self.subTest(grid=bad_grid), self.assertRaises(ValueError):
                verify(bad_grid, '{"moves":"R"}')

        for bad_max_steps in (0, -5, True, False, 1.5, "10", None):
            with self.subTest(max_steps=bad_max_steps), self.assertRaises(ValueError):
                verify(["S.G"], '{"moves":"RR"}', max_steps=bad_max_steps)

    def test_custom_max_steps_boundary(self):
        self.assertEqual(
            verify(["S.G"], '{"moves":"RR"}', max_steps=2),
            {"pass": True, "reason": "valid_path"},
        )
        self.assertEqual(
            verify(["S.G"], '{"moves":"RR"}', max_steps=1),
            {"pass": False, "reason": "exceeds_max_steps"},
        )

    def test_cli_with_output_and_output_file(self):
        bfs_moves = solve_bfs(generate_task(19)["grid"])
        payload = json.dumps({"moves": bfs_moves})

        proc_arg = subprocess.run(
            [sys.executable, "submission/verifier.py", "--seed", "19", "--output", payload],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(json.loads(proc_arg.stdout), {"pass": True, "reason": "valid_path"})

        with tempfile.TemporaryDirectory() as tmp_dir:
            out_file = Path(tmp_dir) / "output.json"
            out_file.write_text(payload, encoding="utf-8-sig")
            proc_file = subprocess.run(
                [
                    sys.executable,
                    "submission/verifier.py",
                    "--seed",
                    "19",
                    "--output-file",
                    str(out_file),
                ],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=True,
            )
            self.assertEqual(json.loads(proc_file.stdout), {"pass": True, "reason": "valid_path"})


if __name__ == "__main__":
    unittest.main()
