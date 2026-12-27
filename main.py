from pathlib import Path

from gui.app import App
from storage.leaderboard import Leaderboard

if __name__ == "__main__":
    scores = Path(__file__).parent / "scores.json"
    App(Leaderboard(scores)).mainloop()
