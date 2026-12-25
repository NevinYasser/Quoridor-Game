import pygame as pg

from .theme import (
    BRASS,
    EDGE,
    HEIGHT,
    INK,
    MUTED,
    PAPER,
    RED,
    WIDTH,
    center,
    font,
    wall_rect,
)

rect, circle, line = pg.draw.rect, pg.draw.circle, pg.draw.line


def text(s, value, pos, size=16, color=INK, anchor="midleft", bold=False):
    label = font(size, bold).render(str(value), True, color)
    s.blit(label, label.get_rect(**{anchor: pos}))


def background():
    s = pg.Surface((WIDTH, HEIGHT))
    s.fill(PAPER)
    for i in range(81):
        x, y = center(i)
        rect(s, "#E6E6E6", (x - 29, y - 29, 59, 59))
    for i in range(9):
        x, y = center(10 * i)
        text(s, chr(65 + i), (x, 689), 13, MUTED, "center")
        text(s, i + 1, (24, y), 13, MUTED, "center")
    line(s, EDGE, (704, 0), (704, 720))
    text(s, "Quoridor", (852, 60), 32, INK, "center", True)
    return s


def pawn(s, x, y, player, scale=1):
    circle(s, (RED, BRASS)[player], (x, y), 20 * scale)
    circle(s, INK, (x, y), 20 * scale, 2)


def draw_wall(s, m, last=False, error=None):
    box = wall_rect(m)
    if error is not None:
        rect(s, "#D62C1A" if error else "#2E9E5B", box)
        return
    rect(s, INK, box)
    if last:
        rect(s, BRASS, box.inflate(4, 4), 2)


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        self.base = background()
        self.buttons = {}

    def button(self, key, title, x, y, w, active=False, enabled=True, h=36):
        box = pg.Rect(x, y, w, h)
        hover = enabled and box.collidepoint(self.mouse)
        if enabled:
            self.buttons[key] = box
        bg = INK if active else "#E6E6E6" if hover else PAPER
        rect(self.screen, bg, box)
        rect(self.screen, INK if active else EDGE, box, 1)
        text(
            self.screen,
            title,
            box.center,
            15,
            PAPER if active else INK if enabled else "#AAAAAA",
            "center",
            bold=active,
        )

    def draw(self, game, mouse):
        self.mouse = mouse
        self.buttons.clear()
        s = self.screen
        s.blit(self.base, (0, 0))
        b = game.board
        p = b.current_player
        preview = game.preview(mouse)
        error = ""
        for i, (move, origin, _) in enumerate(b.history):
            if move.kind == "WALL":
                draw_wall(s, move, i == len(b.history) - 1)
            elif i == len(b.history) - 1:
                x, y = center(origin)
                circle(s, EDGE, (x, y), 16, 2)
        if game.ready:
            for m in b.get_legal_pawn_moves(p):
                point = center(m.square)
                jump = abs(m.square - b.pawns[p]) not in (1, 9)
                circle(s, MUTED, point, 11, 2)
                if jump:
                    circle(s, MUTED, point, 17, 2)
                if preview == m:
                    circle(s, MUTED, point, 7)
            if preview and preview.kind == "WALL":
                error = b.wall_error(preview)
                draw_wall(s, preview, error=error)
        for i in (0, 1):
            x, y = center(b.pawns[i])
            if p == i and b.winner is None:
                circle(s, INK, (x, y), 26, 2)
            pawn(s, x, y, i)

        btn = self.button
        btn("local", "Two players", 730, 116, 119, not game.ai)
        btn("ai", "Computer", 855, 116, 119, game.ai)
        for i, title in enumerate(("Easy", "Medium", "Hard")):
            btn(
                title,
                title,
                730 + i * 83,
                162,
                78,
                game.ai and game.level == title,
                game.ai,
            )
        if game.ai and game.level == "Easy":
            btn("strategy", "Easy strategy   /   " + game.strategy, 730, 204, 244, h=28)
        else:
            text(s, f"Turn {len(b.history) + 1}", (731, 219), 14, MUTED)
            text(s, "First to the far side", (973, 219), 14, MUTED, "midright")
        for i in (0, 1):
            y = 333 - 92 * i
            active = (b.winner if b.winner is not None else p) == i
            box = pg.Rect(730, y, 244, 82)
            rect(s, INK if active else EDGE, box, 2 if active else 1)
            pawn(s, 755, y + 30, i, 0.69)
            text(s, game.name(i), (777, y + 24), 18, bold=True)
            text(s, "Up" if not i else "Down", (960, y + 24), 13, MUTED, "midright")
            for j in range(10):
                color = INK if j < b.walls_left[i] else "#DDDDDD"
                rect(s, color, (747 + j * 14, y + 51, 10, 17))
            text(s, f"{b.walls_left[i]} walls", (960, y + 59), 14, MUTED, "midright")
        mode = game.action
        if mode == "auto":
            mode = "wall" if preview and preview.kind == "WALL" else "pawn"
        btn("pawn", "Move pawn", 730, 433, 119, mode == "pawn")
        btn("wall", "Place wall", 855, 433, 119, mode == "wall")
        orient = (
            preview.orientation if preview and preview.orientation else game.orientation
        )
        btn(
            "rotate",
            "Rotate wall   /   "
            + ("Horizontal" if orient == "H" else "Vertical")
            + "    (R)",
            730,
            477,
            244,
        )
        btn("undo", "Undo", 730, 536, 119, enabled=bool(b.history))
        btn("redo", "Redo", 855, 536, 119, enabled=bool(b.redo_stack))
        btn("reset", "New game", 730, 581, 244)
        line(s, EDGE, (730, 638), (974, 638))
        status = error or game.notice or f"{game.name(p)} to play"
        hint = {
            "auto": "Click a ring or a gap between tiles",
            "pawn": "Click Move pawn again for auto",
            "wall": "Right-click to rotate the wall",
        }[game.action]
        if game.thinking:
            status = f"Thinking…   {game.elapsed:.1f}s" + (
                " / 2.0s" if game.level == "Hard" else ""
            )
            rect(s, EDGE, (731, 684, 242, 4))
            rect(s, RED, (731, 684, int(242 * min(1, game.elapsed / 2)), 4))
        elif b.winner is not None:
            status, hint = game.name(b.winner) + " wins", "Game finished"
        if not game.thinking:
            text(s, hint, (852, 689), 14, MUTED, "center")
        text(s, status, (852, 662), 16, RED, "center", bold=True)
        if b.winner is not None:
            shade = pg.Surface((704, 720), pg.SRCALPHA)
            shade.fill((0, 0, 0, 110))
            s.blit(shade, (0, 0))
            rect(s, PAPER, (150, 263, 404, 194))
            text(
                s,
                game.name(b.winner) + " wins!",
                (352, 316),
                33,
                INK,
                "center",
                True,
            )
            text(
                s,
                f"Finished in {len(b.history)} turns",
                (352, 355),
                17,
                MUTED,
                "center",
            )
            btn("again", "Play again", 191, 388, 153, True)
            btn("back", "Undo last move", 360, 388, 153)
