from enum import Enum

class Difficulty(Enum):
    EASY = (3, 4, 100)
    MEDIUM = (4, 4, 150)
    HARD = (4, 6, 200)

    def __init__(self, rows, cols, points):
        self.rows = rows
        self.cols = cols
        self.points = points