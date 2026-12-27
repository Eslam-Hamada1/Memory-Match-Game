from classes.board import Board
from classes.game import Game
from classes.difficulty import Difficulty
from storage.leaderboard import Leaderboard

level = Difficulty.EASY
game = Game(Board(level.rows, level.cols, "ABCDEF"), "Eslam", level)

positions = {}
for r in range(level.rows):
    for c in range(level.cols):
        value = game.board.get_card(r, c).value
        positions.setdefault(value, []).append((r, c))

for first, second in positions.values():
    game.select_card(*first)
    game.select_card(*second)
    game.check_cards()

assert game.is_game_over()
assert game.attempts == 6
assert game.remaining_pairs() == 0
print(game.get_score())

leaderboard = Leaderboard()
leaderboard.save({
    "name": game.player_name,
    "difficulty": game.difficulty.name,
    "attempts": game.attempts,
    "time": game.elapsed_time(),
    "score": game.get_score(),
})
print(leaderboard.top(level))