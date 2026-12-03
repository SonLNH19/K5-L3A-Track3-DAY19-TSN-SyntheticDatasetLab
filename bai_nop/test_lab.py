import tempfile
import unittest
from pathlib import Path

from dataset import audit, classify, generate, read_jsonl, write_jsonl
from environment import reset, verify
from measure import eval_boards
from model import train


class DatasetTests(unittest.TestCase):
    def test_boards_exclude_training_and_duplicates(self):
        _, train_boards = train()
        boards, _, _ = eval_boards(1000, 12, train_boards)
        layouts = [board for _, board in boards]
        self.assertEqual(len(layouts), len(set(layouts)))
        self.assertTrue(set(layouts).isdisjoint(train_boards))
        self.assertTrue(all(board == reset(seed) for seed, board in boards))

    def test_filter_preserves_failure_and_rejects_only_duplicate_pass(self):
        board = list(reset(0))
        good = {"board": board, "path": "DDDDRRRR", "pass": True, "reason": "delivered"}
        bad = {"board": board, "path": "U", "pass": False, "reason": "blocked or outside at 1"}
        self.assertTrue(verify(board, good["path"])[0])
        kept, rejected = classify([good, bad, good, bad])
        self.assertEqual(kept, [good])
        self.assertEqual([r["rejection_reason"] for r in rejected],
                         [bad["reason"], "duplicate passing route", bad["reason"]])

    def test_generation_roundtrip_and_tampering(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            first = generate(directory)
            contents = [(directory / name).read_bytes() for name in ("runs.jsonl", "kept.jsonl", "rejected.jsonl")]
            self.assertEqual(generate(directory), first)
            self.assertEqual(contents, [(directory / name).read_bytes() for name in ("runs.jsonl", "kept.jsonl", "rejected.jsonl")])
            runs = read_jsonl(directory / "runs.jsonl")
            runs[0]["pass"] = not runs[0]["pass"]
            write_jsonl(directory / "runs.jsonl", runs)
            with self.assertRaises(ValueError):
                audit(directory)


if __name__ == "__main__":
    unittest.main()
