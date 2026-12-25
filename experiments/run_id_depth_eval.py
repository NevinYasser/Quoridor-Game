import csv
from statistics import mean

from .run_tournaments import RESULTS, run

if __name__ == "__main__":
    run([("Hard", "Greedy", i, 1.85) for i in range(2)], "depth.csv", 2)
    with (RESULTS / "depth.csv").open() as f:
        depths = [int(d) for row in csv.DictReader(f) for d in row["depths"].split()]
    print("Mean completed depth", mean(depths))
