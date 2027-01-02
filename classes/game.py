import time
from .board import Board

class Game:
    def __init__(self, board, player_name, difficulty):
        self.board = board
        self.player_name = self.check_player_name(player_name)
        self.difficulty = difficulty
        self.first_card = None
        self.second_card = None
        self.attempts = 0
        self.matched_pairs = 0
        self.start_time = None
        self.end_time = None

    def select_card(self, row, col):
        if self.second_card is not None:
            return False

        card = self.board.get_card(row, col)
        if not card.is_hidden():
            return False

        if self.start_time is None:
            self.start_time = time.monotonic()

        card.reveal()
        if self.first_card is None:
            self.first_card = card
        else:
            self.second_card = card
            self.attempts += 1
        return True

    def check_cards(self):
        if self.first_card is None or self.second_card is None:
            return

        if self.first_card.matches(self.second_card):
            self.first_card.match()
            self.second_card.match()
            self.matched_pairs += 1
            if self.is_game_over():
                self.end_time = time.monotonic()
        else:
            self.first_card.hide()
            self.second_card.hide()

        self.first_card = None
        self.second_card = None

    def is_game_over(self):
        return self.board.all_matched()

    def restart(self):
        self.board = Board(self.board.rows, self.board.cols, self.board.values)
        self.first_card = None
        self.second_card = None
        self.attempts = 0
        self.matched_pairs = 0
        self.start_time = None
        self.end_time = None

    def elapsed_time(self):
        if self.start_time is None:
            return 0
        if self.end_time is not None:
            return self.end_time - self.start_time
        return time.monotonic() - self.start_time

    def get_score(self):
        wasted = self.attempts - self.matched_pairs
        penalized = max(wasted - 3, 0)
        score = (self.matched_pairs * self.difficulty.points - penalized * 10 - int(self.elapsed_time()))
        return max(score, 0)

    def check_player_name(self, player_name):
        name = player_name.strip()
        if not name or len(name) > 20:
            raise ValueError("Name must be 1-20 characters.")
        return name

    def remaining_pairs(self):
        return self.board.rows * self.board.cols // 2 - self.matched_pairs