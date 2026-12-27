import json

class Leaderboard:
    def __init__(self, path="scores.json"):
        self.path = path

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
            return []
        return data if isinstance(data, list) else []

    def save(self, result):
        scores = self.load()
        scores.append(result)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(scores, f)

    def top(self, difficulty, limit=10):
        results = []
        for result in self.load():
            if result["difficulty"] == difficulty.name:
                results.append(result)

        results.sort(key=self.ranking_key)
        return results[:limit]

    def ranking_key(self, result):
        return (-result["score"], result["time"], result["attempts"])