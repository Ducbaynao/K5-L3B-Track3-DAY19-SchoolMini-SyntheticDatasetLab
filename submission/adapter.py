"""Bridge between Quân's generate/evaluate pipeline and Đức's environment/verifier.

Auto-discovers `environment.py` and `verifier.py` in `submission/` or repo root so
when Đức pushes his implementation, `evaluate.py` immediately re-grades saved outputs
using Đức's verifier with zero changes needed. While waiting, falls back cleanly to a
seeded BFS-solvable grid generator and strict verifier matching PHAN_CONG.md.
"""
from __future__ import annotations

import json
import random
import sys
from collections import deque
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
SUBMISSION_DIR = Path(__file__).resolve().parent
for _p in (str(SUBMISSION_DIR), str(ROOT_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

_DIRS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def _bfs_shortest_len(grid: list[str]) -> int | None:
    """Return shortest valid step count from S to G, or None if unsolvable."""
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    start = goal = None
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "S":
                start = (r, c)
            elif ch == "G":
                goal = (r, c)
    if start is None or goal is None:
        return None
    q = deque([(start[0], start[1], 0)])
    seen = {start}
    while q:
        r, c, d = q.popleft()
        if (r, c) == goal:
            return d
        for dr, dc in _DIRS.values():
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and grid[nr][nc] != "#":
                seen.add((nr, nc))
                q.append((nr, nc, d + 1))
    return None


def _fallback_generate_task(task_id: str, seed: int, size: int = 8, obstacle_prob: float = 0.28) -> dict[str, Any]:
    """Generate one deterministic BFS-solvable grid map without leaking the BFS path."""
    rng = random.Random(seed)
    for attempt in range(200):
        grid_chars = []
        for r in range(size):
            row = []
            for c in range(size):
                if (r, c) == (0, 0):
                    row.append("S")
                elif (r, c) == (size - 1, size - 1):
                    row.append("G")
                else:
                    row.append("#" if rng.random() < obstacle_prob else ".")
            grid_chars.append("".join(row))
        bfs_len = _bfs_shortest_len(grid_chars)
        if bfs_len is not None and bfs_len >= size:
            return {
                "task_id": task_id,
                "seed": seed,
                "grid": grid_chars,
                "max_steps": bfs_len * 2 + 4,
                "env_source": "fallback",
            }
        rng.seed(seed * 1009 + attempt + 1)
    # Guaranteed fallback corridor if dense obstacles kept blocking
    plain = ["S" + "." * (size - 1)] + ["." * size for _ in range(size - 2)] + ["." * (size - 1) + "G"]
    return {
        "task_id": task_id,
        "seed": seed,
        "grid": plain,
        "max_steps": (size - 1) * 4,
        "env_source": "fallback",
    }


def load_tasks(
    *,
    num_tasks: int = 15,
    base_seed: int = 2026,
    size: int = 8,
    obstacle_prob: float = 0.28,
    tasks_file: Path | None = None,
) -> list[dict[str, Any]]:
    """Load tasks from file, Đức's `environment.py`, or deterministic BFS fallback."""
    if tasks_file is not None:
        raw = tasks_file.read_text(encoding="utf-8").strip()
        items = json.loads(raw) if raw.startswith("[") else [json.loads(line) for line in raw.splitlines() if line.strip()]
        for idx, it in enumerate(items):
            it.setdefault("task_id", f"map-{idx + 1:03d}")
            it.setdefault("seed", base_seed + idx)
            if "max_steps" not in it:
                bfs_len = _bfs_shortest_len(it["grid"])
                it["max_steps"] = (bfs_len * 2 + 4) if bfs_len is not None else len(it["grid"]) * len(it["grid"][0])
            it.setdefault("env_source", f"file:{tasks_file.name}")
        return items

    try:
        import environment  # type: ignore[import-not-found]

        for fn_name in ("generate_tasks", "make_tasks", "build_tasks"):
            fn = getattr(environment, fn_name, None)
            if callable(fn):
                tasks = list(fn(num_tasks=num_tasks, seed=base_seed))
                for idx, t in enumerate(tasks):
                    t.setdefault("task_id", f"map-{idx + 1:03d}")
                    t.setdefault("env_source", "environment.py")
                    if "max_steps" not in t:
                        bfs_len = _bfs_shortest_len(t["grid"])
                        t["max_steps"] = (bfs_len * 2 + 4) if bfs_len is not None else len(t["grid"]) * 3
                return tasks

        for fn_name in ("generate_task", "generate_map", "create_task", "make_map"):
            fn = getattr(environment, fn_name, None)
            if callable(fn):
                tasks = []
                params = fn.__code__.co_varnames[: fn.__code__.co_argcount]
                for idx in range(num_tasks):
                    seed = base_seed + idx
                    kwargs: dict[str, Any] = {}
                    if "seed" in params:
                        kwargs["seed"] = seed
                    if "size" in params:
                        kwargs["size"] = size
                    if "obstacle_rate" in params:
                        kwargs["obstacle_rate"] = obstacle_prob
                    elif "obstacle_prob" in params:
                        kwargs["obstacle_prob"] = obstacle_prob
                    res = fn(**kwargs) if kwargs else fn(seed)
                    if isinstance(res, list):
                        task = {"task_id": f"map-{idx + 1:03d}", "seed": seed, "grid": res}
                    else:
                        task = dict(res)
                        task.setdefault("task_id", f"map-{idx + 1:03d}")
                        task.setdefault("seed", seed)
                    task["env_source"] = "submission/environment.py"
                    if "max_steps" not in task:
                        task["max_steps"] = max(20, len(task["grid"]) * 4)
                    tasks.append(task)
                return tasks
    except ImportError:
        pass

    return [
        _fallback_generate_task(f"map-{i + 1:03d}", base_seed + i, size=size, obstacle_prob=obstacle_prob)
        for i in range(num_tasks)
    ]


def _fallback_verify(grid: list[str], raw_output: str, max_steps: int | None = None) -> dict[str, Any]:
    """Strict offline verifier matching PHAN_CONG.md contract."""
    if not isinstance(raw_output, str) or not raw_output.strip():
        return {"pass": False, "reason": "empty_output"}

    text = raw_output.strip()
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return {"pass": False, "reason": "invalid_json"}

    if not isinstance(parsed, dict) or "moves" not in parsed:
        return {"pass": False, "reason": "missing_moves_field"}
    moves = parsed["moves"]
    if not isinstance(moves, str) or not moves:
        return {"pass": False, "reason": "empty_or_non_string_moves"}

    if any(ch not in _DIRS for ch in moves):
        return {"pass": False, "reason": "invalid_move_char"}

    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    if max_steps is None:
        max_steps = rows * cols
    if len(moves) > max_steps:
        return {"pass": False, "reason": "exceeds_max_steps"}

    start = goal = None
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "S":
                start = (r, c)
            elif ch == "G":
                goal = (r, c)
    if start is None or goal is None:
        return {"pass": False, "reason": "invalid_grid"}

    r, c = start
    for step_idx, mv in enumerate(moves, 1):
        dr, dc = _DIRS[mv]
        r, c = r + dr, c + dc
        if not (0 <= r < rows and 0 <= c < cols):
            return {"pass": False, "reason": "out_of_bounds", "failed_step": step_idx}
        if grid[r][c] == "#":
            return {"pass": False, "reason": "hit_wall", "failed_step": step_idx}

    if (r, c) != goal:
        return {"pass": False, "reason": "not_at_goal"}
    return {"pass": True, "reason": "ok"}


def verify_output(grid: list[str], raw_output: str, max_steps: int | None = None) -> dict[str, Any]:
    """Verify a raw model output using Đức's `verifier.py` if present, else strict fallback."""
    try:
        import verifier  # type: ignore[import-not-found]

        for fn_name in ("verify", "verify_solution", "check_solution"):
            fn = getattr(verifier, fn_name, None)
            if callable(fn):
                try:
                    res = fn(grid, raw_output, max_steps=max_steps)
                except TypeError:
                    res = fn(grid, raw_output)
                if isinstance(res, dict):
                    passed = bool(res.get("pass", res.get("passed", res.get("ok", False))))
                    return {
                        **res,
                        "pass": passed,
                        "reason": str(res.get("reason") or ("ok" if passed else "failed")),
                        "verifier_source": "submission/verifier.py",
                    }
    except ImportError:
        pass

    res = _fallback_verify(grid, raw_output, max_steps=max_steps)
    res["verifier_source"] = "fallback"
    return res

