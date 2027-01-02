from collections import Counter
from classes.board import Board
 
counts = Counter()
for _ in range(6000):
    counts[Board(3, 4, "ABCDEF").get_card(0, 0).value] += 1
print(counts)  # each letter should be near 1000
