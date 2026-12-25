import csv
from concurrent.futures import ProcessPoolExecutor
from time import perf_counter

from ai.alphabeta_agent import AlphaBetaAgent
from ai.easy_agents import GreedyAgent, RandomAgent
from ai.minimax_agent import MinimaxAgent
from core.board import GameState

from .run_tournaments import RESULTS


def position(seed):
    b = GameState()
    random, greedy = RandomAgent(seed), GreedyAgent()
    for i in range(3 + seed % 26):
        move = (greedy if i % 3 == 0 else random).choose_move(b)
        b.play(move)
        if b.winner is not None:
            b.unmake_move()
            break
    return b


def compare(seed):
    b = position(seed)
    row = [seed]
    scores = []
    for agent in (MinimaxAgent(), AlphaBetaAgent()):
        start = perf_counter()
        scores.append(agent.fixed(b)[0])
        row.extend((agent.nodes, perf_counter() - start))
    assert scores[0] == scores[1]
    return row


if __name__ == "__main__":
    RESULTS.mkdir(exist_ok=True)
    with (
        ProcessPoolExecutor(4) as pool,
        (RESULTS / "pruning.csv").open("w", newline="") as f,
    ):
        writer = csv.writer(f)
        writer.writerow(["seed", "plain", "plain_seconds", "pruned", "pruned_seconds"])
        writer.writerows(pool.map(compare, range(20)))
