DEFAULT = (10.0, 3.5, 1.5, 1.2)


def evaluate(board, max_player, depth_remaining=0, weights=DEFAULT):
    p, q = max_player, 1 - max_player
    winner = board.winner
    if winner is not None:
        return (100000 + depth_remaining) * (1 if winner == p else -1)
    race = board.distance(q) - board.distance(p)
    stock = board.walls_left[p] - board.walls_left[q]
    mobility = len(board.get_legal_pawn_moves(p)) - len(board.get_legal_pawn_moves(q))
    direct = (8 - board.pawns[0] // 9, board.pawns[1] // 9)
    detour = race - direct[q] + direct[p]
    a, b, c, d = weights
    return a * race + b * stock + c * mobility + d * detour
