from time import perf_counter

from .easy_agents import GreedyAgent
from .minimax_agent import MinimaxAgent


class AlphaBetaAgent(MinimaxAgent):
    pruning = True

    def __init__(self, budget=1.85, **kwargs):
        super().__init__(**kwargs)
        self.budget = min(1.85, budget)

    def choose_move(self, board):
        self.deadline = perf_counter() + self.budget
        self.nodes = self.completed = 0
        self.root = board.current_player
        best = GreedyAgent().choose_move(board)
        try:
            while True:
                score, move = self.search(board, self.completed + 1, pv=best)
                self.completed += 1
                best = move
                if abs(score) >= 90000:
                    break
        except TimeoutError:
            pass
        return best
