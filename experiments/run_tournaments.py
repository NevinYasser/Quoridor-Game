import argparse
import csv
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from time import perf_counter

from ai.alphabeta_agent import AlphaBetaAgent
from ai.easy_agents import GreedyAgent, RandomAgent
from ai.minimax_agent import MinimaxAgent
from core.board import GameState

MATCHES = [
    ("Medium", "Greedy"),
    ("Hard", "Greedy"),
    ("Hard", "Medium"),
    ("Hard", "Random"),
]
RESULTS = Path(__file__).resolve().parents[1] / "results"


def play(job):
    first, second, game, budget = job
    agents = {
        "Hard": AlphaBetaAgent(budget),
        "Medium": MinimaxAgent(),
        "Greedy": GreedyAgent(),
        "Random": RandomAgent(game),
    }
    names = (first, second)[:: 1 if game % 2 == 0 else -1]
    b = GameState()
    depths, times = [], []
    # Two random turns per player, so games differ. Each pair of games shares
    # an opening with sides swapped. These turns are not counted in plies.
    opener = RandomAgent(game // 2)
    for _ in range(4):
        b.play(opener.choose_move(b))
    for ply in range(200):
        name = names[b.current_player]
        agent = agents[name]
        start = perf_counter()
        move = agent.choose_move(b)
        if name == "Hard":
            times.append(perf_counter() - start)
            depths.append(agent.completed)
        b.play(move)
        if b.winner is not None:
            break
    return {
        "a": first,
        "b": second,
        "game": game,
        "starter": names[0],
        "winner": names[b.winner] if b.winner is not None else "Draw",
        "plies": ply + 1,
        "budget": budget,
        "depths": " ".join(map(str, depths)),
        "max_seconds": max(times, default=0),
    }


def run(jobs, filename, workers):
    RESULTS.mkdir(exist_ok=True)
    with (
        ProcessPoolExecutor(workers) as pool,
        (RESULTS / filename).open("w", newline="") as f,
    ):
        for i, row in enumerate(pool.map(play, jobs)):
            if not i:
                writer = csv.DictWriter(f, fieldnames=row)
                writer.writeheader()
            writer.writerow(row)
            f.flush()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--games", type=int, default=50)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--budget", type=float, default=1.85)
    args = parser.parse_args()
    jobs = [(a, b, i, args.budget) for i in range(args.games) for a, b in MATCHES]
    run(jobs, "games.csv", args.workers)
