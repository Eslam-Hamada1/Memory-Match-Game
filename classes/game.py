import time
from board import Board


class Game:
    def __init__(self, board):
        self.board = board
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