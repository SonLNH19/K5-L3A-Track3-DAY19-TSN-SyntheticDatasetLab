import unittest
from environment import reference, reset, verify


class LabTests(unittest.TestCase):
    def test_verifier(self):
        board = ("..#..", ".....", ".....", ".....", ".....")
        for path, reason in [
            ("DDDDRRRR", "delivered"), ("", "expected nonempty move string"),
            ({"result": "PASS"}, "expected nonempty move string"),
            ("RR", "blocked or outside at 2"), ("U", "blocked or outside at 1"),
            ("DDDDRRRRU", "moves after delivery at 8"),
            ("DDDDRRRRUD", "moves after delivery at 8"),
            ("DDDD?RRRR", "unknown move at 5"),
            ("D", "goal not reached"),
            ("PASS", "unknown move at 1"),
            ("DU" * 4 + "DDDDRRRR", "delivered"),
            ("DU" * 4 + "DDDDRRRRU", "over 16 moves"),
        ]:
            with self.subTest(path=path):
                self.assertEqual(verify(board, path), (reason == "delivered", reason))

    def test_route_depends_on_board(self):
        route = "DDDDRRRR"
        self.assertEqual(verify(reset(0), route), (True, "delivered"))
        self.assertEqual(verify(reset(1), route), (False, "blocked or outside at 2"))

    def test_reference(self):
        board = ("..#..", ".....", ".....", ".....", ".....")
        route = reference(board)
        self.assertEqual(len(route), 8)
        self.assertEqual(verify(board, route), (True, "delivered"))
        blocked_board = (".####", "#####", "#####", "#####", "####.")
        self.assertIsNone(reference(blocked_board))
