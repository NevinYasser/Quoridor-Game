from math import inf

from .constants import EAST, EDGES, GOALS, NORTH, SOUTH, WALLS, WEST
from .move import PAWNS, WALL_MOVES
from .pathfinding import PathFinder


def geometry(m):
    i = m.square
    v = (m.row + 1) * 10 + m.col + 1
    if m.orientation == "H":
        return ((i, SOUTH), (i + 1, SOUTH), (i + 9, NORTH), (i + 10, NORTH)), (
            v - 1,
            v,
            v + 1,
        )
    return ((i, EAST), (i + 9, EAST), (i + 1, WEST), (i + 10, WEST)), (
        v - 10,
        v,
        v + 10,
    )


GEOMETRY = {m: geometry(m) for m in WALL_MOVES}


class GameState:
    def __init__(self):
        self.pawns = [4, 76]
        self.walls_left = [WALLS, WALLS]
        self.h_walls = [False] * 64
        self.v_walls = [False] * 64
        self.blocked = [0] * 81
        self.contacts = [int(i % 10 in (0, 9) or i // 10 in (0, 9)) for i in range(100)]
        self.current_player = 0
        self.finder = PathFinder()
        self.history = []
        self.redo_stack = []

    def clone(self):
        other = GameState()
        for key, value in vars(self).items():
            if isinstance(value, list):
                setattr(other, key, value.copy())
        other.current_player = self.current_player
        return other

    @property
    def winner(self):
        for p in (0, 1):
            if self.pawns[p] // 9 == GOALS[p]:
                return p
        return None

    def distance(self, p, start=None):
        return self.finder.shortest_path(
            self.blocked, self.pawns[p] if start is None else start, GOALS[p]
        )[0]

    def path(self, p):
        _, i, parent = self.finder.shortest_path(self.blocked, self.pawns[p], GOALS[p])
        route = []
        while i >= 0:
            route.append(i)
            i = parent[i]
        return route[::-1]

    def get_legal_pawn_moves(self, player):
        i, opponent = self.pawns[player], self.pawns[1 - player]
        moves = []
        for j, bit in EDGES[i]:
            if self.blocked[i] & bit:
                continue
            if j != opponent:
                moves.append(PAWNS[j])
            elif not self.blocked[j] & bit and (2 * j - i, bit) in EDGES[j]:
                moves.append(PAWNS[2 * j - i])
            else:
                for k, side in EDGES[j]:
                    if (side <= 2) != (bit <= 2) and not self.blocked[j] & side:
                        moves.append(PAWNS[k])
        return moves

    def flip_edges(self, move):
        for square, bit in GEOMETRY[move][0]:
            self.blocked[square] ^= bit

    def wall_error(self, move, force_bfs=False):
        if not self.walls_left[self.current_player]:
            return "No walls left"
        if move not in GEOMETRY:
            return "Outside the board"
        i = move.row * 8 + move.col
        h = move.orientation == "H"
        if (self.v_walls if h else self.h_walls)[i]:
            return "Walls cannot cross"
        grid, step, pos = (
            (self.h_walls, 1, move.col) if h else (self.v_walls, 8, move.row)
        )
        if grid[i] or (pos and grid[i - step]) or (pos < 7 and grid[i + step]):
            return "Walls cannot overlap"
        # A cut needs at least two contacts with the border or existing walls.
        a, b, c = GEOMETRY[move][1]
        v = self.contacts
        if force_bfs or bool(v[a]) + bool(v[b]) + bool(v[c]) >= 2:
            self.flip_edges(move)
            try:
                for p in (0, 1):
                    if self.distance(p) == inf:
                        return f"Blocks Player {p + 1}'s path"
            finally:
                self.flip_edges(move)
        return ""

    def is_legal_wall(self, wr, wc, orientation, return_reason=False):
        from .move import Move

        error = self.wall_error(Move("WALL", wr, wc, orientation))
        return (not error, error) if return_reason else not error

    def change_wall(self, m, p, delta):
        self.flip_edges(m)
        grid = self.h_walls if m.orientation == "H" else self.v_walls
        grid[m.row * 8 + m.col] = delta > 0
        for v in GEOMETRY[m][1]:
            self.contacts[v] += delta
        self.walls_left[p] -= delta

    def make_move(self, move):
        """Fast internal transition for previously validated moves."""
        p = self.current_player
        self.history.append((move, self.pawns[p], p))
        if move.kind == "PAWN":
            self.pawns[p] = move.square
        else:
            self.change_wall(move, p, 1)
        self.current_player = 1 - p

    def unmake_move(self):
        move, old, p = self.history.pop()
        self.current_player = p
        if move.kind == "PAWN":
            self.pawns[p] = old
        else:
            self.change_wall(move, p, -1)
        return move

    def play(self, move):
        if self.winner is not None:
            raise ValueError("Game over")
        if move.kind == "WALL":
            error = self.wall_error(move)
            if error:
                raise ValueError(error)
        elif move not in self.get_legal_pawn_moves(self.current_player):
            raise ValueError("Choose a highlighted square")
        self.make_move(move)
        self.redo_stack.clear()

    def undo(self, computer=False):
        if self.history:
            count = (
                2
                if computer and self.current_player == 0 and len(self.history) >= 2
                else 1
            )
            self.redo_stack.append(
                tuple(self.unmake_move() for _ in range(count))[::-1]
            )

    def redo(self):
        if self.redo_stack:
            for move in self.redo_stack.pop():
                self.make_move(move)
