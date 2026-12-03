"""Measure how often model rollouts pass the verifier on boards unseen in training.

Run from the repo root:
    python -B bai_nop/measure.py
    python -B bai_nop/measure.py --eval-start 1000 --eval-count 200 --k 8 --alphas 0 0.1 0.5 1 2
    python -B bai_nop/measure.py --out bai_nop/metrics.json

Every number printed here is recomputed from seeds, so anyone can rerun it and get the same output.
"""
import argparse
import json
import re
from collections import Counter

import model
from environment import reset, verify


def reason_kind(reason):
    """'blocked or outside at 3' -> 'blocked or outside' so reasons can be counted."""
    return re.sub(r" at \d+$", "", reason)


def eval_boards(start, count, train_boards):
    """Boards for eval seeds, minus those seen in training and duplicates within eval."""
    train_set = set(train_boards)
    seen = set(train_set)
    kept, dropped_train, dropped_dup = [], 0, 0
    for seed in range(start, start + count):
        board = reset(seed)
        if board in train_set:
            dropped_train += 1
        elif board in seen:
            dropped_dup += 1
        else:
            seen.add(board)
            kept.append((seed, board))
    return kept, dropped_train, dropped_dup


def evaluate(boards, counts, k):
    """Run k rollouts per board. The rollout seed is board_seed * 1000 + i, never hash()."""
    passed, mixed, reasons, pass_lengths = 0, 0, Counter(), []
    for board_seed, board in boards:
        wins = 0
        for i in range(k):
            path = model.rollout(board, counts, board_seed * 1000 + i)
            ok, reason = verify(board, path)
            reasons[reason_kind(reason)] += 1
            if ok:
                wins += 1
                pass_lengths.append(len(path))
        passed += wins
        mixed += 0 < wins < k
    total = len(boards) * k
    return {
        "rollouts": total,
        "pass": passed,
        "pass_rate": round(passed / total, 4) if total else None,
        "mixed_tasks": mixed,
        "mixed_rate": round(mixed / len(boards), 4) if boards else None,
        "mean_pass_length": round(sum(pass_lengths) / len(pass_lengths), 3) if pass_lengths else None,
        "reasons": dict(sorted(reasons.items())),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--eval-start", type=int, default=1000)
    parser.add_argument("--eval-count", type=int, default=200)
    parser.add_argument("--k", type=int, default=8, help="rollouts per board")
    parser.add_argument("--alphas", type=float, nargs="*", default=None,
                        help="override model.ALPHA for a sweep (needs a module-level ALPHA)")
    parser.add_argument("--out", help="also write the results as JSON")
    args = parser.parse_args()

    counts, train_boards = model.train()
    boards, dropped_train, dropped_dup = eval_boards(args.eval_start, args.eval_count, train_boards)
    print(f"train boards: {len(train_boards)} ({len(set(train_boards))} distinct), count keys: {len(counts)}")
    print(f"eval seeds {args.eval_start}..{args.eval_start + args.eval_count - 1}: kept {len(boards)}, "
          f"dropped {dropped_train} seen in train, {dropped_dup} duplicate within eval; k = {args.k}")

    default_alpha = getattr(model, "ALPHA", None)
    alphas = args.alphas if args.alphas else [default_alpha]
    runs = []
    try:
        for alpha in alphas:
            if alpha is not None:
                model.ALPHA = alpha
            runs.append({"setting": f"model ALPHA={alpha}", **evaluate(boards, counts, args.k)})
        # Baseline: the same rollout with no counts, so any gain must come from training.
        if default_alpha is not None:
            model.ALPHA = default_alpha
        runs.append({"setting": f"no counts ALPHA={default_alpha}", **evaluate(boards, {}, args.k)})
    finally:
        if default_alpha is not None:
            model.ALPHA = default_alpha

    print(f"\n{'setting':<26}{'pass_rate':>10}{'mixed':>8}{'len':>7}  reasons")
    for run in runs:
        print(f"{run['setting']:<26}{run['pass_rate']!s:>10}{run['mixed_rate']!s:>8}"
              f"{run['mean_pass_length']!s:>7}  {run['reasons']}")

    if args.out:
        result = {"eval_start": args.eval_start, "eval_count": args.eval_count, "k": args.k,
                  "train_boards": len(train_boards), "eval_boards": len(boards),
                  "dropped_seen_in_train": dropped_train, "dropped_duplicate": dropped_dup,
                  "runs": runs}
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print(f"\nwrote {args.out}")


if __name__ == "__main__":
    main()
