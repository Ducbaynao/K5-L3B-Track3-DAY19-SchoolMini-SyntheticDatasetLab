"""Verify grid pathfinding outputs using only the Python standard library."""

import argparse
import json
from pathlib import Path

try:
    from environment import MOVES, generate_task, validate_grid
except ImportError:
    from submission.environment import MOVES, generate_task, validate_grid


class _DuplicateKeyError(ValueError):
    """Raised when a JSON object contains duplicate keys."""


def _reject_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise _DuplicateKeyError(f"duplicate key: {key}")
        obj[key] = value
    return obj


def _result(passed, reason):
    return {"pass": passed, "reason": reason}


def verify(grid, raw_output, max_steps=100):
    """Verify a raw model output against a grid and step limit.

    Raises ValueError for invalid grid or max_steps configuration.
    Returns {"pass": bool, "reason": str} for model output evaluation.
    """
    start, goal = validate_grid(grid)
    if type(max_steps) is not int or max_steps < 1:
        raise ValueError("max_steps must be a positive integer")

    if not isinstance(raw_output, str):
        return _result(False, "raw_output_not_string")
    if not raw_output.strip():
        return _result(False, "empty_output")

    try:
        parsed = json.loads(raw_output, object_pairs_hook=_reject_duplicate_keys)
    except _DuplicateKeyError:
        return _result(False, "duplicate_json_key")
    except json.JSONDecodeError:
        return _result(False, "invalid_json")

    if not isinstance(parsed, dict):
        return _result(False, "output_not_json_object")

    if "moves" not in parsed:
        return _result(False, "missing_moves_field")
    if len(parsed) != 1:
        return _result(False, "extra_fields")

    moves = parsed["moves"]
    if not isinstance(moves, str):
        return _result(False, "moves_not_string")
    if not moves:
        return _result(False, "empty_moves")
    if any(move not in MOVES for move in moves):
        return _result(False, "invalid_move_character")
    if len(moves) > max_steps:
        return _result(False, "exceeds_max_steps")

    rows, cols = len(grid), len(grid[0])
    r, c = start
    for move in moves:
        dr, dc = MOVES[move]
        r += dr
        c += dc
        if not (0 <= r < rows and 0 <= c < cols):
            return _result(False, "out_of_bounds")
        if grid[r][c] == "#":
            return _result(False, "hit_wall")

    if (r, c) != goal:
        return _result(False, "did_not_reach_goal")
    return _result(True, "valid_path")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=19)
    parser.add_argument("--size", type=int, default=5)
    parser.add_argument("--obstacle-rate", type=float, default=0.2)
    parser.add_argument("--max-attempts", type=int, default=1000)
    parser.add_argument("--max-steps", type=int, default=100)
    output_group = parser.add_mutually_exclusive_group(required=True)
    output_group.add_argument("--output", help="Raw model output string")
    output_group.add_argument(
        "--output-file",
        help="Path to UTF-8 file containing raw model output",
    )
    args = parser.parse_args()

    try:
        if args.output_file is not None:
            raw_output = Path(args.output_file).read_text(encoding="utf-8-sig")
        else:
            raw_output = args.output
        task = generate_task(
            args.seed, args.size, args.obstacle_rate, args.max_attempts
        )
        result = verify(task["grid"], raw_output, max_steps=args.max_steps)
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(2, f"error: {error}\n")

    print(json.dumps(result))


if __name__ == "__main__":
    main()
