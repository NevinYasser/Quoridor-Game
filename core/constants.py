SIZE = 9
WALLS = 10
GOALS = (8, 0)
NORTH, SOUTH, EAST, WEST = 1, 2, 4, 8
EDGES = tuple(
    tuple(
        (i + step, bit)
        for step, bit, allowed in (
            (-9, NORTH, i >= 9),
            (9, SOUTH, i < 72),
            (1, EAST, i % 9 < 8),
            (-1, WEST, i % 9 > 0),
        )
        if allowed
    )
    for i in range(81)
)
