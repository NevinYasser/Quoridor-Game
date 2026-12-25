import os

os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame as pg

from core.move import Move
from ui.game_controller import Game, Renderer

if __name__ == "__main__":
    pg.display.init()
    pg.font.init()
    screen = pg.display.set_mode((1000, 720))
    game = Game()
    view = Renderer(screen)
    view.draw(game, (-1, -1))
    pg.image.save(screen, "opening.png")
    game.control("local")
    for row in (1, 7, 2, 6, 3, 5):
        game.board.play(Move("PAWN", row, 4))
    for wall in [(2, 3, "V"), (5, 4, "V"), (6, 2, "H"), (2, 5, "H")]:
        game.board.play(Move("WALL", *wall))
    game.board.play(Move("PAWN", 4, 4))
    view.draw(game, (387, 325))
    pg.image.save(screen, "midgame.png")
