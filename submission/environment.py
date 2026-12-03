"""Generate reproducible, solvable grid tasks using only the standard library."""

import argparse
from collections import deque
import json
import math
import random


MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def validate_grid(grid):
    """Validate a rectangular grid and return its start and goal coordinates."""
    if not isinstance(grid, list) or not grid:
        raise ValueError("grid must be a non-empty list of strings")
    if any(not isinstance(row, str) or not row for row in grid):
        raise ValueError("grid rows must be non-empty strings")
    if any(len(row) != len(grid[0]) for row in grid):
        raise ValueError("grid rows must have equal lengths")
    if any(cell not in "SG.#" for row in grid for cell in row):
        raise ValueError("grid may contain only S, G, . and #")
    positions = {}
    for marker in "SG":
        cells = [(r, c) for r, row in enumerate(grid)
                 for c, cell in enumerate(row) if cell == marker]
        if len(cells) != 1:
            raise ValueError(f"grid must contain exactly one {marker}")
        positions[marker] = cells[0]
    return positions["S"], positions["G"]


def solve_bfs(grid):
    """Return a shortest U/D/L/R path, or None if the goal is unreachable."""
    start, goal = validate_grid(grid)
    queue = deque([start])
    parents = {start: None}
    while queue:
        current = queue.popleft()
        if current == goal:
            path = []
            while current != start:
                previous, move = parents[current]
                path.append(move)
                current = previous
            return "".join(reversed(path))
        for move, (dr, dc) in MOVES.items():
            r, c = current[0] + dr, current[1] + dc
            neighbor = (r, c)
            if (0 <= r < len(grid) and 0 <= c < len(grid[0])
                    and grid[r][c] != "#" and neighbor not in parents):
                parents[neighbor] = (current, move)
                queue.append(neighbor)
    return None


def generate_task(seed, size=5, obstacle_rate=0.2, max_attempts=1000):
    """Generate a solvable square grid. The returned task excludes its solution.

    obstacle_rate is the probability of a wall in each non-endpoint cell,
    before rejecting unreachable grids. It is not a guaranteed final wall ratio.
    """
    if type(seed) is not int:
        raise ValueError("seed must be an integer")
    if type(size) is not int or size < 2:
        raise ValueError("size must be an integer >= 2")
    if (type(obstacle_rate) not in (int, float)
            or not math.isfinite(obstacle_rate) or not 0 <= obstacle_rate <= 1):
        raise ValueError("obstacle_rate must be a finite number between 0 and 1")
    if type(max_attempts) is not int or max_attempts < 1:
        raise ValueError("max_attempts must be a positive integer")

    rng = random.Random(seed)
    for _ in range(max_attempts):
        start, goal = rng.sample(range(size * size), 2)
        cells = ["#" if rng.random() < obstacle_rate else "."
                 for _ in range(size * size)]
        cells[start], cells[goal] = "S", "G"
        grid = ["".join(cells[r * size:(r + 1) * size]) for r in range(size)]
        if solve_bfs(grid) is not None:
            return {
                "task_id": f"grid-{size}-{float(obstacle_rate)!r}-{seed}",
                "seed": seed,
                "grid": grid,
            }
    raise RuntimeError(f"Could not generate a solvable grid in {max_attempts} attempts")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=19)
    parser.add_argument("--size", type=int, default=5)
    parser.add_argument("--obstacle-rate", type=float, default=0.2)
    parser.add_argument("--max-attempts", type=int, default=1000)
    args = parser.parse_args()
    try:
        task = generate_task(args.seed, args.size, args.obstacle_rate, args.max_attempts)
    except (ValueError, RuntimeError) as error:
        parser.exit(2, f"error: {error}\n")
    print(json.dumps(task, indent=2))
    # Diagnostic output only: never include this reference in the model prompt.
    print("Reference solution (debug only):", solve_bfs(task["grid"]))


if __name__ == "__main__":
    main()
