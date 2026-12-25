from ai.minimax_agent import MinimaxAgent

from .run_pruning_eval import position
from .run_tournaments import RESULTS

if __name__ == "__main__":
    for seed in range(8, 100):
        b = position(seed)
        old = MinimaxAgent().choose_move(b)
        if old.kind == "WALL":
            new = MinimaxAgent(weights=(10, 22, 1.5, 1.2)).choose_move(b)
            if new.kind == "PAWN":
                message = f"position({seed}), depth 3\n3.5: {old}\n22: {new}\n"
                print(message)
                RESULTS.mkdir(exist_ok=True)
                (RESULTS / "weights.txt").write_text(message)
                break
    else:
        raise RuntimeError("No decision change found")
