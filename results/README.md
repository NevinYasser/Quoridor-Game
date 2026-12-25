# Recorded results

Each row counts wins for the first named opponent. Greedy is the default Easy setting. Games stop at 200 plies.

| Match | Games | Wins | Losses | Draws | Win rate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Medium vs Greedy | 50 | 44 | 6 | 0 | 88% |
| Hard vs Greedy | 50 | 35 | 15 | 0 | 70% |
| Hard vs Medium | 50 | 21 | 26 | 3 | 42% |
| Hard vs Random | 50 | 50 | 0 | 0 | 100% |

![Win rates](wins.png)

Each pair of games starts with the same two random turns per player, then swaps sides. Plies exclude these opening turns.

Across 20 positions at depth three, Minimax averaged 7,816.9 nodes (404.2 ms) and ordered alpha-beta averaged 607.5 nodes (39.2 ms). Both returned the same score on every position. Pruning saved 92.2% of nodes. Ordering adds work per node, so runtime does not fall by exactly the same proportion.

![Pruning](pruning.png)

Across 3843 Hard turns in all tournament games, the mean completed depth was 5.64 plies (median 5). The chart shows two profile games. A forced result ends search early. The longest Hard decision across the profiles and tournaments was 1.8764 s.

![Depth](depth.png)

## Wall inventory sensitivity

With a higher inventory weight the search preserves a wall and moves the pawn. Coordinates below are zero-based. Rebuild the position with the indicated seed.

~~~
position(9), depth 3
3.5: Move(kind='WALL', row=5, col=3, orientation='H')
22: Move(kind='PAWN', row=3, col=2, orientation=None)
~~~
