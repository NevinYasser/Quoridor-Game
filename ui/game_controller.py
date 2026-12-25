import traceback
from queue import SimpleQueue
from threading import Event, Thread
from time import perf_counter

import pygame as pg

from ai.alphabeta_agent import AlphaBetaAgent
from ai.easy_agents import GreedyAgent, RandomAgent
from ai.minimax_agent import MinimaxAgent
from core.board import GameState

from .renderer import Renderer
from .theme import HEIGHT, WIDTH, target


class Game:
    def __init__(self):
        self.board = GameState()
        self.ai = True
        self.level = "Medium"
        self.strategy = "Greedy"
        self.action = "auto"
        self.orientation = "H"
        self.generation = 0
        self.cancel = Event()
        self.results = SimpleQueue()
        self.thinking = False
        self.started = 0
        self.message, self.expires = "", 0

    @property
    def elapsed(self):
        return perf_counter() - self.started

    @property
    def notice(self):
        return self.message if perf_counter() < self.expires else ""

    @property
    def ready(self):
        return self.board.winner is None and not (
            self.ai and self.board.current_player == 1
        )

    def name(self, p):
        return self.level + " AI" if self.ai and p else f"Player {p + 1}"

    def preview(self, mouse):
        return target(mouse, self.action, self.orientation) if self.ready else None

    def invalidate(self):
        self.cancel.set()
        self.generation += 1
        self.thinking = False
        self.action = "auto"
        self.expires = 0

    def control(self, key, mouse=(-1, -1)):
        if key in ("rotate", "wall", "pawn"):
            if not self.ready:
                return
            if key == "rotate":
                m = self.preview(mouse)
                current = m.orientation if m and m.orientation else self.orientation
                self.orientation = "V" if current == "H" else "H"
                self.action = "wall"
            else:
                self.action = "auto" if self.action == key else key
            return
        if key in ("local", "ai") and self.ai == (key == "ai"):
            return
        self.invalidate()
        if key in ("local", "ai", "reset", "again"):
            if key in ("local", "ai"):
                self.ai = key == "ai"
            self.board = GameState()
        elif key in ("undo", "back"):
            self.board.undo(self.ai)
        elif key == "redo":
            self.board.redo()
        elif key in ("Easy", "Medium", "Hard"):
            self.level = key
        elif key == "strategy":
            self.strategy = "Random" if self.strategy == "Greedy" else "Greedy"

    def click(self, pos, buttons):
        for key, box in buttons.items():
            if box.collidepoint(pos):
                self.control(key, pos)
                return
        move = self.preview(pos)
        if move:
            try:
                self.board.play(move)
                self.action = "auto"
                self.expires = 0
            except ValueError as e:
                self.message, self.expires = str(e), perf_counter() + 1.6

    def tick(self):
        while not self.results.empty():
            generation, move = self.results.get()
            if generation == self.generation:
                self.board.play(move)
                self.thinking = False
        if self.ready or self.board.winner is not None or self.thinking:
            return
        self.cancel = Event()
        self.started = perf_counter()
        self.thinking = True
        token, cancel, board = self.generation, self.cancel, self.board.clone()
        agent = {
            "Hard": AlphaBetaAgent(cancel=cancel),
            "Medium": MinimaxAgent(cancel=cancel),
            "Easy": GreedyAgent() if self.strategy == "Greedy" else RandomAgent(),
        }[self.level]

        def think():
            try:
                move = agent.choose_move(board)
            except Exception:  # noqa: BLE001 - isolate worker failures and keep the game playable
                if cancel.is_set():
                    return
                traceback.print_exc()
                move = GreedyAgent().choose_move(board)
            if not cancel.is_set():
                self.results.put((token, move))

        Thread(target=think, daemon=True).start()


def run():
    pg.display.init()
    pg.font.init()
    pg.display.set_caption("Quoridor  |  Classic")
    screen = pg.display.set_mode((WIDTH, HEIGHT))
    game, renderer = Game(), Renderer(screen)
    clock = pg.time.Clock()
    running = True
    while running:
        for e in pg.event.get():
            if e.type == pg.QUIT:
                running = False
            elif e.type == pg.KEYDOWN:
                if e.key in (pg.K_r, pg.K_SPACE):
                    game.control("rotate", pg.mouse.get_pos())
                elif e.key == pg.K_ESCAPE:
                    game.action = "auto"
                elif e.mod & pg.KMOD_CTRL and e.key in (pg.K_z, pg.K_y):
                    game.control("undo" if e.key == pg.K_z else "redo")
            elif e.type == pg.MOUSEBUTTONDOWN:
                if e.button == 1:
                    game.click(e.pos, renderer.buttons)
                elif e.button == 3:
                    game.control("rotate", e.pos)
        game.tick()
        renderer.draw(game, pg.mouse.get_pos())
        pg.display.flip()
        clock.tick(60)
    game.invalidate()
    pg.quit()
