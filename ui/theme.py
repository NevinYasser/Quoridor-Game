from functools import lru_cache

import pygame as pg

from core.move import Move

WIDTH, HEIGHT = 1000, 720
PAPER = "#FFFFFF"
INK = "#222222"
MUTED = "#666666"
RED = "#C0392B"
BRASS = "#D99A1E"
EDGE = "#BBBBBB"
PITCH = 70
ORIGIN = 72


@lru_cache(None)
def font(size, bold=False):
    return pg.font.SysFont("segoeui", size, bold)


def center(i):
    return ORIGIN + i % 9 * PITCH, 80 + (8 - i // 9) * PITCH


def target(pos, action, orientation):
    x, y = pos[0] - ORIGIN, pos[1] - 80
    if not (-29 <= x <= 589 and -29 <= y <= 589):
        return None
    col, row = (x + 35) // 70, (y + 35) // 70
    dx, dy = abs(x - col * 70), abs(y - row * 70)
    if action == "pawn" or (action == "auto" and max(dx, dy) < 29):
        return Move("PAWN", 8 - row, col)
    if action == "auto" and dx != dy:
        orientation = "H" if dy > dx else "V"
    return Move("WALL", 7 - max(0, min(7, y // 70)), max(0, min(7, x // 70)), orientation)


def wall_rect(m):
    x, y = center(m.square)
    if m.orientation == "H":
        return pg.Rect(x - 29, y - 40, 128, 10)
    return pg.Rect(x + 30, y - 99, 10, 128)
