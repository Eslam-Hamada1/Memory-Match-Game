import random
from .card import Card

class Board:
    def __init__(self, rows, cols, values):
        if rows*cols % 2 != 0:
            raise ValueError("Board size must be even to allow for pairs of cards.")
        self.rows = rows
        self.cols = cols
        self.values = values
        self.grid = self.build_grid(values)
        
    def build_grid(self, values):
            pairs = self.rows * self.cols // 2
            unique = list(dict.fromkeys(values))
            if len(unique) < pairs:
                raise ValueError("Not enough unique values for this board.")
            
            cards = []
            for value in random.sample(unique, pairs):
                cards.append(Card(value))
                cards.append(Card(value))
            
            random.shuffle(cards)

            grid = []
            for row in range(self.rows):
                start = row * self.cols
                end = start + self.cols
                grid.append(cards[start:end])

            return grid
            
    def get_card(self, row, col):
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        raise IndexError("Row or column out of bounds.")

    def all_matched(self):
        for row in self.grid:
            for card in row:
                if not card.is_matched():
                    return False
        return True