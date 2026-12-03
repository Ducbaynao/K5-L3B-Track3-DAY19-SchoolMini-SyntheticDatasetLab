"""Run from repository root: python -m unittest discover -s submission/tests -v."""

import sys
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from environment import generate_task, solve_bfs


class EnvironmentTests(unittest.TestCase):
    def test_known_shortest_path_and_unreachable_grid(self):
        self.assertEqual(solve_bfs(["S#G", "..."]), "DRRU")
        self.assertIsNone(solve_bfs(["S#G"]))

    def test_reproducible_solvable_tasks(self):
        for seed in range(100):
            with self.subTest(seed=seed):
                task = generate_task(seed)
                self.assertEqual(task, generate_task(seed))
                self.assertEqual(set(task), {"task_id", "seed", "grid"})
                grid = task["grid"]
                path = solve_bfs(grid)
                self.assertIsNotNone(path)
                r, c = next((r, c) for r, row in enumerate(grid)
                            for c, cell in enumerate(row) if cell == "S")
                # Replay independently of the BFS transition implementation.
                for move in path:
                    if move == "U":
                        r -= 1
                    elif move == "D":
                        r += 1
                    elif move == "L":
                        c -= 1
                    elif move == "R":
                        c += 1
                    else:
                        self.fail("Unknown move")
                    self.assertTrue(0 <= r < len(grid) and 0 <= c < len(grid[0]))
                    self.assertNotEqual(grid[r][c], "#")
                self.assertEqual(grid[r][c], "G")

    def test_invalid_grid(self):
        for grid in ([], ["SG", "."], ["SSG"], ["S?G"], ["..."], "SG"):
            with self.subTest(grid=grid), self.assertRaises(ValueError):
                solve_bfs(grid)

    def test_invalid_generation_parameters(self):
        for kwargs in ({"size": 1}, {"size": True}, {"seed": "19"},
                       {"obstacle_rate": -0.1}, {"obstacle_rate": float("nan")},
                       {"max_attempts": 0}):
            params = {"seed": 19, **kwargs}
            with self.subTest(params=params), self.assertRaises(ValueError):
                generate_task(**params)

    def test_generation_stops_after_attempt_limit(self):
        with self.assertRaises(RuntimeError):
            generate_task(seed=19, size=5, obstacle_rate=1, max_attempts=1)


if __name__ == "__main__":
    unittest.main()
