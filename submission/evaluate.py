"""Quân — Re-evaluate saved raw outputs offline and filter PASS/FAIL datasets."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

SUBMISSION_DIR = Path(__file__).resolve().parent
if str(SUBMISSION_DIR) not in sys.path:
    sys.path.insert(0, str(SUBMISSION_DIR))

from adapter import verify_output  # noqa: E402


def evaluate_file(input_path: Path, out_dir: Path) -> dict[str, Any]:
    rows = [json.loads(line) for line in input_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    api_errors: list[dict[str, Any]] = []
    reason_counts: Counter[str] = Counter()
    per_task: dict[str, list[bool]] = defaultdict(list)
    verifier_sources: set[str] = set()

    for row in rows:
        if row.get("api_error") is not None or row.get("raw_output") is None:
            api_errors.append(row)
            continue

        verdict = verify_output(row["grid"], row["raw_output"], max_steps=row.get("max_steps"))
        verifier_sources.add(verdict.get("verifier_source", "unknown"))
        enriched = {
            **row,
            "pass": bool(verdict["pass"]),
            "reason": verdict["reason"],
            "verifier_source": verdict.get("verifier_source", "unknown"),
        }
        per_task[row["task_id"]].append(bool(verdict["pass"]))
        if verdict["pass"]:
            accepted.append(enriched)
        else:
            rejected.append(enriched)
            reason_counts[verdict["reason"]] += 1

    out_dir.mkdir(parents=True, exist_ok=True)
    for name, items in (("accepted.jsonl", accepted), ("rejected.jsonl", rejected), ("api_errors.jsonl", api_errors)):
        (out_dir / name).write_text(
            "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in items),
            encoding="utf-8",
        )

    evaluated_count = len(accepted) + len(rejected)
    pass_rate = round(len(accepted) / evaluated_count, 4) if evaluated_count else 0.0

    all_pass = sum(1 for vs in per_task.values() if vs and all(vs))
    all_fail = sum(1 for vs in per_task.values() if vs and not any(vs))
    mixed = len(per_task) - all_pass - all_fail

    summary = {
        "input_file": str(input_path),
        "verifier_sources": sorted(verifier_sources),
        "total_calls": len(rows),
        "api_errors": len(api_errors),
        "evaluated_outputs": evaluated_count,
        "pass_count": len(accepted),
        "fail_count": len(rejected),
        "pass_rate": pass_rate,
        "fail_reasons": dict(reason_counts.most_common()),
        "tasks_total": len(per_task),
        "tasks_all_pass": all_pass,
        "tasks_mixed_pass_fail": mixed,
        "tasks_all_fail": all_fail,
    }
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    ap = argparse.ArgumentParser(description="Offline evaluate/regrade saved raw_runs.jsonl.")
    ap.add_argument("--input", type=Path, default=SUBMISSION_DIR / "data" / "raw_runs.jsonl")
    ap.add_argument("--out-dir", type=Path, default=SUBMISSION_DIR / "data")
    args = ap.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Input file not found: {args.input}")

    s = evaluate_file(args.input, args.out_dir)
    print("=== Evaluation Summary (Offline Regrade) ===")
    print(f"Verifier source   : {', '.join(s['verifier_sources']) or 'none'}")
    print(f"Total calls       : {s['total_calls']}")
    print(f"API errors        : {s['api_errors']} (excluded from PASS/FAIL denominator)")
    print(f"Evaluated outputs : {s['evaluated_outputs']}")
    print(f"PASS              : {s['pass_count']}")
    print(f"FAIL              : {s['fail_count']}")
    print(f"PASS rate         : {s['pass_count']}/{s['evaluated_outputs']} = {s['pass_rate'] * 100:.2f}%")
    print(f"Tasks breakdown   : {s['tasks_all_pass']} all-PASS, {s['tasks_mixed_pass_fail']} mixed, {s['tasks_all_fail']} all-FAIL (out of {s['tasks_total']})")
    print(f"FAIL reasons      : {s['fail_reasons']}")


if __name__ == "__main__":
    main()

