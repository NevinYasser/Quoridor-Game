from random import Random

from core.move import WALL_MOVES

from .base_agent import BaseAgent


class RandomAgent(BaseAgent):
    def __init__(self, seed=None):
        self.random = Random(seed)

    def choose_move(self, board):
        p = board.current_player
        moves = board.get_legal_pawn_moves(p)
        if board.walls_left[p] and (not moves or self.random.random() < 0.5):
            walls = list(WALL_MOVES)
            self.random.shuffle(walls)
            for m in walls:
                if not board.wall_error(m):
                    return m
        return self.random.choice(moves)


class GreedyAgent(BaseAgent):
    def choose_move(self, board):
        p = board.current_player
        return min(
            board.get_legal_pawn_moves(p), key=lambda m: board.distance(p, m.square)
        )
