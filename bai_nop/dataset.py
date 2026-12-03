"""Generate and audit reproducible, verifier-labelled delivery routes."""
import argparse
import json
from collections import Counter
from pathlib import Path

from environment import verify
from measure import eval_boards
from model import rollout, train

DATA = Path(__file__).resolve().parent / "data"
EVAL_START, EVAL_COUNT, K = 1000, 12, 8


def classify(runs):
    """Keep the first passing occurrence of each (board, path)."""
    kept, rejected, seen = [], [], set()
    for run in runs:
        key = (tuple(run["board"]), run["path"])
        if not run["pass"]:
            rejected.append({**run, "rejection_reason": run["reason"]})
        elif key in seen:
            rejected.append({**run, "rejection_reason": "duplicate passing route"})
        else:
            seen.add(key)
            kept.append(run)
    return kept, rejected


def write_jsonl(path, rows):
    with path.open("w", encoding="utf-8", newline="\n") as output:
        for row in rows:
            output.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_jsonl(path):
    with path.open(encoding="utf-8") as source:
        return [json.loads(line) for line in source if line.strip()]


def audit(directory=DATA):
    runs, kept, rejected = (read_jsonl(directory / name) for name in
                            ("runs.jsonl", "kept.jsonl", "rejected.jsonl"))
    for run in runs:
        ok, reason = verify(run["board"], run["path"])
        if (run["pass"], run["reason"]) != (ok, reason):
            raise ValueError("verifier mismatch")
    expected_kept, expected_rejected = classify(runs)
    if kept != expected_kept or rejected != expected_rejected:
        raise ValueError("filtered files do not match runs")
    passed = sum(run["pass"] for run in runs)
    reasons = Counter(row["rejection_reason"] for row in rejected)
    print(f"runs={len(runs)} pass={passed} fail={len(runs)-passed} kept={len(kept)} rejected={len(rejected)}")
    print(f"rejection reasons: {dict(sorted(reasons.items()))}")
    return len(runs), passed, len(kept), len(rejected)


def generate(directory=DATA):
    counts, train_boards = train()
    boards, dropped_train, dropped_dup = eval_boards(EVAL_START, EVAL_COUNT, train_boards)
    runs = []
    for board_seed, board in boards:
        for i in range(K):
            seed = board_seed * 1000 + i
            path = rollout(board, counts, seed)
            ok, reason = verify(board, path)
            runs.append({"board_seed": board_seed, "board": board, "rollout_seed": seed,
                         "path": path, "pass": ok, "reason": reason})
    kept, rejected = classify(runs)
    directory.mkdir(parents=True, exist_ok=True)
    for name, rows in (("runs.jsonl", runs), ("kept.jsonl", kept), ("rejected.jsonl", rejected)):
        write_jsonl(directory / name, rows)
    print(f"boards={len(boards)} dropped_train={dropped_train} dropped_duplicate={dropped_dup} k={K}")
    return audit(directory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("generate", "audit"))
    args = parser.parse_args()
    (generate if args.command == "generate" else audit)()
