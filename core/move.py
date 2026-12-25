from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Move:
    kind: str
    row: int
    col: int
    orientation: str | None = None

    @property
    def square(self):
        return self.row * 9 + self.col


PAWNS = tuple(Move("PAWN", *divmod(i, 9)) for i in range(81))
WALL_MOVES = tuple(Move("WALL", *divmod(i, 8), o) for o in "HV" for i in range(64))
