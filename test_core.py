from classes.board import Board
from classes.game import Game
from classes.difficulty import Difficulty
from storage.leaderboard import Leaderboard

level = Difficulty.EASY
game = Game(Board(level.rows, level.cols, "ABCDEF"), "Eslam", level)

# game
print(game.select_card(0, 0))
print(game.select_card(0, 0))
print(game.select_card(0, 1))
game.check_cards()
print(game.attempts)         

game.restart()
print(game.attempts)

print(Leaderboard().top(level))