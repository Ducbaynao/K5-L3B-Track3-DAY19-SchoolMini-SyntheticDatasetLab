"""Quân — Generate candidate grid pathfinding solutions and store untouched raw outputs."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import uuid
from pathlib import Path
from typing import Any

from openai import OpenAI

SUBMISSION_DIR = Path(__file__).resolve().parent
ROOT_DIR = SUBMISSION_DIR.parent
if str(SUBMISSION_DIR) not in sys.path:
    sys.path.insert(0, str(SUBMISSION_DIR))

from adapter import load_tasks  # noqa: E402

SYSTEM_PROMPT = """You solve 2D grid pathfinding puzzles.
Grid legend:
- 'S': start cell (row, col)
- 'G': goal cell
- '.': walkable empty cell
- '#': wall obstacle (cannot enter)

Allowed moves:
- 'U': up (row - 1)
- 'D': down (row + 1)
- 'L': left (col - 1)
- 'R': right (col + 1)

Rules:
1. Each character in "moves" takes 1 step from S without leaving the grid or stepping onto '#'.
2. Your path MUST end on 'G' and have length <= max_steps.
3. Reply with ONE raw JSON object ONLY, matching {"moves": "RRDD"}. Do NOT wrap in ```json fences or add explanation."""


def _load_env(env_path: Path) -> None:
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def build_prompt(task: dict[str, Any]) -> str:
    grid = task["grid"]
    rows = len(grid)
    cols = len(grid[0]) if rows else 0
    start = goal = None
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch == "S":
                start = (r, c)
            elif ch == "G":
                goal = (r, c)
    col_hdr = "       " + " ".join(str(c) for c in range(cols))
    grid_lines = "\n".join(f"row {r}: " + " ".join(row) for r, row in enumerate(grid))
    return (
        f"Task ID: {task['task_id']}\n"
        f"Grid size: {rows}x{cols} (0-indexed rows 0..{rows - 1}, cols 0..{cols - 1})\n"
        f"Start S: {start}, Goal G: {goal}\n"
        f"Max steps: {task['max_steps']}\n\n"
        f"Grid:\n{col_hdr}\n{grid_lines}\n\n"
        f"Find a valid U/D/L/R path from S={start} to G={goal} avoiding '#' and staying inside bounds.\n"
        f'Return ONE raw JSON object ONLY: {{"moves": "..."}}'
    )


def call_model(
    client: OpenAI,
    *,
    model: str,
    prompt: str,
    temperature: float,
    max_tokens: int,
    min_interval: float,
    last_call: list[float],
) -> tuple[str | None, str | None]:
    """Call LLM with pacing & retry; returns (raw_output, api_error)."""
    for attempt in range(5):
        gap = min_interval - (time.time() - last_call[0])
        if gap > 0:
            time.sleep(gap)
        last_call[0] = time.time()
        try:
            resp = client.chat.completions.create(
                model=model,
                temperature=temperature,
                max_completion_tokens=max_tokens,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
            )
            text = resp.choices[0].message.content
            return (text if text is not None else ""), None
        except Exception as exc:  # noqa: BLE001
            if attempt == 4:
                return None, f"{type(exc).__name__}: {str(exc)[:240]}"
            wait = min(60, 2 ** attempt * 4)
            print(f"  [retry {attempt + 1}] {type(exc).__name__} -> sleep {wait}s", flush=True)
            time.sleep(wait)
    return None, "UnknownError"


def main() -> None:
    _load_env(ROOT_DIR / ".env")
    ap = argparse.ArgumentParser(description="Generate grid pathfinding dataset via LLM.")
    ap.add_argument("--num-tasks", type=int, default=15)
    ap.add_argument("--runs-per-task", type=int, default=3)
    ap.add_argument("--size", type=int, default=5)
    ap.add_argument("--obstacle-prob", type=float, default=0.24)
    ap.add_argument("--seed", type=int, default=3000)
    ap.add_argument("--temperature", type=float, default=0.7)
    ap.add_argument("--max-tokens", type=int, default=512)
    ap.add_argument("--min-interval", type=float, default=4.2)
    ap.add_argument("--model", default=os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite"))
    ap.add_argument("--tasks", type=Path, default=None, help="Optional JSON/JSONL tasks file from Đức")
    ap.add_argument("--out", type=Path, default=SUBMISSION_DIR / "data" / "raw_runs.jsonl")
    ap.add_argument("--append", action="store_true")
    args = ap.parse_args()

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("GEMINI_BASE_URL") or os.getenv("OPENAI_BASE_URL")
    if not api_key:
        raise SystemExit("Missing GEMINI_API_KEY / OPENAI_API_KEY in .env or environment.")

    client = OpenAI(api_key=api_key, base_url=base_url, timeout=30.0, max_retries=0)
    tasks = load_tasks(
        num_tasks=args.num_tasks,
        base_seed=args.seed,
        size=args.size,
        obstacle_prob=args.obstacle_prob,
        tasks_file=args.tasks,
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    mode = "a" if args.append else "w"
    batch_id = uuid.uuid4().hex[:8]
    last_call = [0.0]
    total = len(tasks) * args.runs_per_task
    print(f"Generating {len(tasks)} tasks x {args.runs_per_task} runs = {total} calls using {args.model}...", flush=True)

    done = 0
    api_err_cnt = 0
    with args.out.open(mode, encoding="utf-8") as f:
        for task in tasks:
            prompt = build_prompt(task)
            for run_idx in range(1, args.runs_per_task + 1):
                done += 1
                raw_out, api_err = call_model(
                    client,
                    model=args.model,
                    prompt=prompt,
                    temperature=args.temperature,
                    max_tokens=args.max_tokens,
                    min_interval=args.min_interval,
                    last_call=last_call,
                )
                if api_err is not None:
                    api_err_cnt += 1
                row = {
                    "run_id": f"{batch_id}-{task['task_id']}-r{run_idx}",
                    "task_id": task["task_id"],
                    "seed": task["seed"],
                    "run_index": run_idx,
                    "grid": task["grid"],
                    "max_steps": task["max_steps"],
                    "env_source": task.get("env_source", "unknown"),
                    "prompt": prompt,
                    "model": args.model,
                    "generation_config": {
                        "temperature": args.temperature,
                        "max_tokens": args.max_tokens,
                        "max_steps": task["max_steps"],
                    },
                    "raw_output": raw_out,
                    "api_error": api_err,
                }
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                preview = (raw_out or "").replace("\n", " ")[:48]
                status = f"ERR({api_err[:30]})" if api_err else repr(preview)
                print(f"  [{done}/{total}] {task['task_id']} r{run_idx}: {status}", flush=True)

    print(f"Saved {done} records ({api_err_cnt} api_errors) to {args.out}")


if __name__ == "__main__":
    main()

