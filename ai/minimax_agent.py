import itertools
from math import inf
from time import perf_counter

from core.move import WALL_MOVES

from .base_agent import BaseAgent
from .evaluation import DEFAULT, evaluate


def cuts(route):
    for x, y in itertools.pairwise(route):
        r, c = divmod(min(x, y), 9)
        if abs(x - y) == 9:
            if c < 8:
                yield WALL_MOVES[r * 8 + c]
            if c:
                yield WALL_MOVES[r * 8 + c - 1]
        else:
            if r < 8:
                yield WALL_MOVES[64 + r * 8 + c]
            if r:
                yield WALL_MOVES[64 + (r - 1) * 8 + c]


def nearby(i, m):
    r, c = divmod(i, 9)
    return max(abs(m.row - r), abs(m.col - c))


NEAR = [
    tuple(
        m for m in sorted(WALL_MOVES, key=lambda m: nearby(i, m)) if nearby(i, m) <= 2
    )
    for i in range(81)
]


def candidates(board, ordered=False, pv=None):
    p = board.current_player
    pawns = board.get_legal_pawn_moves(p)
    if ordered:
        pawns.sort(key=lambda m: board.distance(p, m.square))
    walls = []
    if board.walls_left[p]:
        # Reserve slots for both paths, local defense and extensions of existing walls.
        seen = set()

        def take(options, limit):
            for m in options:
                if len(walls) >= limit:
                    break
                if m not in seen:
                    seen.add(m)
                    if not board.wall_error(m):
                        walls.append(m)

        take(cuts(board.path(1 - p)), 8)
        take(cuts(board.path(p)), 10)
        take(NEAR[board.pawns[1 - p]], 12)
        take(NEAR[board.pawns[p]], 14)
        for last, _, _ in reversed(board.history):
            if last.kind == "WALL":
                take(NEAR[last.square], 16)
                break
    moves = pawns + walls
    if pv in moves:
        moves.remove(pv)
        moves.insert(0, pv)
    return moves


class MinimaxAgent(BaseAgent):
    pruning = False

    def __init__(self, depth=3, weights=DEFAULT, cancel=None):
        self.depth = depth
        self.weights = weights
        self.cancel = cancel
        self.deadline = inf
        self.nodes = self.completed = 0

    def search(self, board, depth, alpha=-inf, beta=inf, pv=None):
        self.nodes += 1
        if perf_counter() >= self.deadline or (self.cancel and self.cancel.is_set()):
            raise TimeoutError
        if not depth or board.winner is not None:
            return evaluate(board, self.root, depth, self.weights), None
        maximizing = board.current_player == self.root
        best, choice = (-inf if maximizing else inf), None
        for m in candidates(board, self.pruning, pv):
            board.make_move(m)
            try:
                score, _ = self.search(board, depth - 1, alpha, beta)
            finally:
                board.unmake_move()
            if score > best if maximizing else score < best:
                best, choice = score, m
            if self.pruning:
                if maximizing:
                    alpha = max(alpha, best)
                else:
                    beta = min(beta, best)
                if alpha >= beta:
                    break
        return best, choice

    def fixed(self, board):
        self.nodes = 0
        self.root = board.current_player
        self.deadline = inf
        result = self.search(board, self.depth)
        self.completed = self.depth
        return result

    def choose_move(self, board):
        return self.fixed(board)[1]
