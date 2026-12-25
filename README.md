# Quoridor · Classic

Race to the opposite row on a 9 × 9 board. Red (Player 1) starts at the bottom, plays first and heads up to row 9. Gold (Player 2 or the computer) heads down to row 1. Each turn, move your pawn or spend one of ten walls. A wall spans two tiles, cannot cross or overlap another wall, and must leave both players a route to their goals.

![Opening position with the computer selected](opening.png)

## Play

Use Python 3.11 or newer. In this folder, run the following commands.

~~~powershell
python -m pip install -r requirements.txt
python main.py
~~~

In Visual Studio Code, open this folder, select the Python interpreter with pygame-ce installed and press **F5** to start **Play Quoridor**. The included launch configuration uses Microsoft's Python Debugger. For speed measurements, use the command line outside the debugger.

| Action | How to play |
| --- | --- |
| Move | Click a ring. A double ring means you can jump over or around the other pawn. |
| Place a wall | Hover in the gap between tiles. The preview snaps to a nearby intersection. Green means legal. Red shows the reason below the controls. Click to commit. |
| Choose an orientation | Press R or Space, right-click, or use Rotate wall. Click Place wall to lock placement to the selected orientation. |
| Restore automatic selection | Press Escape, click the locked tool again, or finish a move. |
| Undo or redo | Ctrl+Z or Ctrl+Y. Against the computer, undo normally takes back a pair. During search it takes back the pending human move. |
| Change opponent | Two players or Computer starts a new game when switching modes. Change difficulty during a game without resetting. Click Easy strategy to switch between Greedy and Random. |
| Finish | Reach any square of your target row. Play again or undo the final turn. |

![A possible jump and a legal wall preview](midgame.png)

## Implementation notes

- **core** stores squares as integers. Four bits per tile describe the blocked directions. Walls update four bits and three vertex contact counts. A segment touching the border or existing walls at fewer than two vertices cannot cut a route. For other placements the engine temporarily toggles the edges and checks both routes with breadth-first search. Pawn occupancy affects jumping but never counts as a permanent obstacle.
- **ai** shares one search implementation between plain depth-three Minimax and iterative deepening with alpha-beta. The search considers every pawn move and up to 16 legal walls, prioritizing path cuts, nearby defense and extensions near the last wall. This cap keeps Medium responsive but can miss a good distant wall. Human wall placement has no such limit.
- **Hard** searches the previous best move first, then advancing pawns and candidate walls. The clock is checked at each node. The 1.85-second search budget reserves time for returning a move within two seconds. A completed iteration replaces the fallback move. Every speculative move unwinds in a finally block.
- **Easy** follows the shortest path by default. Random chooses between moving and trying a wall with equal probability while walls remain.
- **ui** draws the board with flat shapes and plain colors, with Player 1 at the bottom. The display targets 60 FPS. A background worker searches a private board copy. A cancellation event and generation number prevent a late result from changing a replacement game.

### Evaluation

Scores are relative to the player at the search root. A win earns 100,000 plus remaining depth. A loss receives the negative equivalent. These scores favor earlier wins and later losses.

| Weight | Feature | Reason |
| ---: | --- | --- |
| 10 | Opponent distance minus own distance | A one-step lead sets the scale. |
| 3.5 | Own walls minus opponent walls | Preserve options without making a useful detour too expensive. |
| 1.5 | Own legal pawn moves minus opponent moves | Reward space to maneuver and jump. |
| 1.2 | Opponent detour minus own detour | Give a small additional reward for forcing a longer route than the direct row distance. |

These are hand-chosen starting values. The [recorded results](results/README.md) include a repeatable example of changing the inventory weight to 22.

## Verify and reproduce

Run from the project folder. The tournament uses four worker processes by default. Use the workers option to adjust CPU usage. Rerunning an experiment replaces its corresponding CSV.

~~~powershell
python -m pytest -q
python -m experiments.run_tournaments --games 50 --workers 10
python -m experiments.run_pruning_eval
python -m experiments.run_id_depth_eval
python -m experiments.weight_sensitivity
python -m experiments.plot_results
python -m experiments.screenshots
~~~

The four distinct pairings cover both the Easy comparison and the Greedy strength target. Game indices start at zero and alternate the starting player. Each pair of games shares a random opening of two turns per player. Random uses the game index as its seed. The 200-ply draw limit applies only to experiments. Timed searches vary with machine load.

The pruning experiment compares the same positions and move sets at equal depth, checks the scores match, and records elapsed seconds and nodes. The separate depth profile uses two complete games, one with each side starting.

## Project materials

The source, tests, screenshots and experimental data are local. No public repository or hosted demo video link has been supplied. The implementation was produced with Codex from the provided project specification, implementation plan and reference photograph. Review the course originality and attribution requirements before submitting.
