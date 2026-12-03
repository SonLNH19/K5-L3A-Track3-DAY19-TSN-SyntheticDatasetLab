"""A delivery route is a sequence of moves on a synthetic square grid."""
from collections import deque
from random import Random

MOVES = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}
SIZE = 5
MAX_MOVES = 16
START, GOAL = (0, 0), (SIZE - 1, SIZE - 1)


def step(board, pos, move):
    dx, dy = MOVES[move]
    x, y = pos[0] + dx, pos[1] + dy
    if 0 <= x < SIZE and 0 <= y < SIZE and board[y][x] == ".":
        return x, y
    return None


def reference(board):
    """Return a shortest route by BFS, or None if the goal is unreachable."""
    queue = deque([(START, "")])
    seen = {START}
    while queue:
        pos, path = queue.popleft()
        if pos == GOAL:
            return path
        for move in MOVES:
            dest = step(board, pos, move)
            if dest is not None and dest not in seen:
                seen.add(dest)
                queue.append((dest, path + move))
    return None


def reset(seed):
    """Generate a reproducible board with a reachable goal."""
    rng = Random(seed)
    while True:
        board = tuple("".join("." if (x, y) in (START, GOAL) or rng.random() > 0.26
                              else "#" for x in range(SIZE)) for y in range(SIZE))
        if reference(board) is not None:
            return board


def verify(board, path):
    """Replay the submitted moves and stop at the first rule violation."""
    if not isinstance(path, str) or not path:
        return False, "expected nonempty move string"
    if len(path) > MAX_MOVES:
        return False, f"over {MAX_MOVES} moves"
    pos = START
    for index, move in enumerate(path, 1):
        if move not in MOVES:
            return False, f"unknown move at {index}"
        pos = step(board, pos, move)
        if pos is None:
            return False, f"blocked or outside at {index}"
        if pos == GOAL and index != len(path):
            return False, f"moves after delivery at {index}"
    return (True, "delivered") if pos == GOAL else (False, "goal not reached")
