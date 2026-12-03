"""A counting model: learn moves from reference routes, then sample routes with a fixed seed.

The model state is (position, exits), where exits lists the open directions at that cell in
MOVES order, e.g. "DR". Counting by position alone would ignore the walls of the board.
"""
from collections import Counter, defaultdict
from random import Random

from environment import GOAL, MAX_MOVES, MOVES, START, reference, reset, step

TRAIN_SEEDS = range(200)
# Add-ALPHA smoothing over all four moves, so the model can still pick a blocked move.
# Measured with measure.py; 0.5 keeps the pass rate near the middle (see README).
ALPHA = 0.5


def exits(board, pos):
    """Open directions from pos, in the fixed order of MOVES, e.g. 'DR'."""
    return "".join(move for move in MOVES if step(board, pos, move) is not None)


def train(seeds=TRAIN_SEEDS):
    """Count the reference move taken at each (position, exits) state.

    Returns (counts, boards): counts maps (pos, exits) to a Counter of moves, and boards is the
    list of training boards so callers can drop eval boards that were seen in training.
    """
    counts = defaultdict(Counter)
    boards = []
    for seed in seeds:
        board = reset(seed)
        boards.append(board)
        pos = START
        for move in reference(board):
            counts[(pos, exits(board, pos))][move] += 1
            pos = step(board, pos, move)
    return dict(counts), boards


def rollout(board, counts, seed):
    """Sample a route from START. The same board, counts and seed always give the same route.

    Stops when the goal is reached, after MAX_MOVES moves, or right after a blocked move (kept in
    the route so the verifier reports where it failed).
    """
    rng = Random(seed)
    moves = list(MOVES)
    pos, path = START, ""
    while pos != GOAL and len(path) < MAX_MOVES:
        seen = counts.get((pos, exits(board, pos)), {})
        weights = [seen.get(move, 0) + ALPHA for move in moves]
        move = rng.choices(moves, weights=weights)[0] if sum(weights) > 0 else rng.choice(moves)
        path += move
        pos = step(board, pos, move)
        if pos is None:
            break
    return path
