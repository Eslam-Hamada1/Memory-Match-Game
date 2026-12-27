"""Tkinter interface. Game rules stay in classes/, saving stays in storage/."""
import tkinter as tk
from tkinter import messagebox

from classes.board import Board
from classes.difficulty import Difficulty
from classes.game import Game

# symbol -> its own colour, so pairs are easy to remember
SYMBOLS = {
    "★": "#e8920c", "●": "#2563eb", "▲": "#16a34a", "■": "#7c3aed",
    "◆": "#0891b2", "♥": "#dc2626", "♣": "#065f46", "♠": "#111827",
    "☀": "#ea580c", "☂": "#db2777", "♫": "#4f46e5", "✿": "#be123c",
}
BG, PANEL, HOVER = "#171a2f", "#252a4a", "#343a66"
TEXT, MUTED = "#f4f5ff", "#9ba1c9"
ACCENT, ACCENT_HOVER = "#ff6b6b", "#ff8787"
BACK, BACK_HOVER, GOLD = "#4c56a6", "#6572cc", "#ffd166"
FONT = "Segoe UI"
MISMATCH_DELAY_MS = 800


def rounded(canvas, x1, y1, x2, y2, radius, **options):
    """Draw a rounded rectangle as a smoothed polygon."""
    points = (x1 + radius, y1, x2 - radius, y1, x2, y1, x2, y1 + radius,
              x2, y2 - radius, x2, y2, x2 - radius, y2, x1 + radius, y2,
              x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1)
    return canvas.create_polygon(points, smooth=True, **options)


class CardTile(tk.Canvas):
    """The picture of one card."""
    WIDTH, HEIGHT = 96, 108

    def __init__(self, parent, on_click):
        super().__init__(parent, width=self.WIDTH, height=self.HEIGHT,
                         bg=BG, highlightthickness=0, cursor="hand2")
        self.card = None
        self.bind("<Button-1>", lambda event: on_click())
        self.bind("<Enter>", lambda event: self.paint(self.card, True))
        self.bind("<Leave>", lambda event: self.paint(self.card))

    def paint(self, card, hover=False):
        self.card = card
        self.delete("all")
        w, h = self.WIDTH, self.HEIGHT
        middle = (w / 2, h / 2)
        if card.is_hidden():
            rounded(self, 2, 2, w - 2, h - 2, 18,
                    fill=BACK_HOVER if hover else BACK)
            rounded(self, 10, 10, w - 10, h - 10, 12,
                    fill="", outline="#8b95e0", width=2)
            self.create_text(*middle, text="?", fill=TEXT,
                             font=(FONT, 26, "bold"))
            return
        matched = card.is_matched()
        rounded(self, 2, 2, w - 2, h - 2, 18,
                fill=GOLD if matched else "#ffffff")
        self.create_text(*middle, text=card.value,
                         fill="#171a2f" if matched else SYMBOLS[card.value],
                         font=("Segoe UI Symbol", 38))


class App(tk.Tk):
    def __init__(self, leaderboard):
        super().__init__()
        self.leaderboard = leaderboard
        self.game = None
        self.tiles = {}
        self.stat_labels = {}
        self.screen = None
        self.hide_job = None
        self.tick_job = None
        self.title("Memory Match")
        self.geometry("760x680")
        self.resizable(False, False)
        self.configure(bg=BG)
        self.show_menu()

    # ---------- building blocks ----------
    def new_screen(self):
        self.cancel_jobs()
        if self.screen:
            self.screen.destroy()
        self.screen = tk.Frame(self, bg=BG)
        self.screen.place(relx=0.5, rely=0.5, anchor="center")

    def cancel_jobs(self):
        for job in (self.hide_job, self.tick_job):
            if job:
                self.after_cancel(job)
        self.hide_job = self.tick_job = None

    def text(self, value, size=12, color=TEXT, parent=None, bold=False):
        label = tk.Label(parent or self.screen, text=value, fg=color,
                         bg=(parent or self.screen)["bg"],
                         font=(FONT, size, "bold" if bold else "normal"))
        label.pack(pady=4)
        return label

    def button(self, value, command, parent=None, primary=False,
               width=18, side="top"):
        normal = ACCENT if primary else PANEL
        hover = ACCENT_HOVER if primary else HOVER
        widget = tk.Button(
            parent or self.screen, text=value, command=command, width=width,
            bg=normal, fg=TEXT, activebackground=hover, activeforeground=TEXT,
            relief="flat", bd=0, pady=8, cursor="hand2",
            font=(FONT, 12, "bold"))
        widget.bind("<Enter>", lambda event: widget.config(bg=hover))
        widget.bind("<Leave>", lambda event: widget.config(bg=normal))
        widget.pack(side=side, padx=5, pady=5)
        return widget

    def row(self):
        frame = tk.Frame(self.screen, bg=BG)
        frame.pack(pady=10)
        return frame

    # ---------- screens ----------
    def show_menu(self):
        self.new_screen()
        fan = self.row()
        for symbol in ("★", "♥", "◆"):
            tk.Label(fan, text=symbol, bg="#ffffff", fg=SYMBOLS[symbol],
                     width=3, pady=8, font=("Segoe UI Symbol", 28)
                     ).pack(side="left", padx=6)
        self.text("Memory Match", 38, bold=True)
        self.text("Find every pair in as few tries as you can.", 13, MUTED)
        self.text("")
        self.button("New game", self.show_setup, primary=True)
        self.button("Leaderboard", self.show_leaderboard)
        self.button("Exit", self.destroy)

    def show_setup(self):
        self.new_screen()
        self.text("Who’s playing?", 24, bold=True)
        name = tk.Entry(self.screen, font=(FONT, 16), justify="center",
                        bg=PANEL, fg=TEXT, insertbackground=TEXT,
                        relief="flat", width=22)
        name.pack(pady=12, ipady=8)
        name.focus()

        level = tk.StringVar(value=Difficulty.EASY.name)
        choices = self.row()
        for option in Difficulty:
            tk.Radiobutton(
                choices, variable=level, value=option.name, indicatoron=False,
                text=f"{option.name.title()}\n{option.rows} × {option.cols}",
                width=10, pady=10, bd=0, relief="flat", offrelief="flat",
                bg=PANEL, fg=TEXT, selectcolor=BACK_HOVER,
                activebackground=HOVER, activeforeground=TEXT,
                cursor="hand2", font=(FONT, 12, "bold")
            ).pack(side="left", padx=5)

        def start(event=None):
            self.start_game(name.get(), Difficulty[level.get()])

        name.bind("<Return>", start)
        self.button("Start game", start, primary=True)
        self.button("Main menu", self.show_menu)

    def start_game(self, name, level):
        try:
            board = Board(level.rows, level.cols, list(SYMBOLS))
            self.game = Game(board, name, level)
        except ValueError as error:
            messagebox.showerror("Can’t start", str(error))
            return
        self.show_game()

    def show_game(self):
        self.new_screen()
        bar = self.row()
        self.stat_labels = {}
        for key in ("Time", "Attempts", "Matched", "Left", "Score"):
            box = tk.Frame(bar, bg=PANEL, width=112, height=66)
            box.pack(side="left", padx=4)
            box.pack_propagate(False)
            value = self.text("", 17, GOLD if key == "Score" else TEXT,
                              box, bold=True)
            value.pack_configure(pady=(6, 0))
            self.text(key, 9, MUTED, box).pack_configure(pady=0)
            self.stat_labels[key] = value

        grid = self.row()
        self.tiles = {}
        for r in range(self.game.difficulty.rows):
            for c in range(self.game.difficulty.cols):
                tile = CardTile(grid, lambda r=r, c=c: self.on_card(r, c))
                tile.grid(row=r, column=c, padx=4, pady=4)
                self.tiles[r, c] = tile

        controls = self.row()
        self.button("Restart", self.restart, controls, width=14, side="left")
        self.button("Main menu", self.show_menu, controls,
                    width=14, side="left")
        self.draw_cards()
        self.tick()

    # ---------- gameplay ----------
    def on_card(self, row, col):
        if not self.game.select_card(row, col):
            return
        self.draw_cards()
        first, second = self.game.first_card, self.game.second_card
        if second is None:
            return
        if first.matches(second):
            self.resolve()
        else:
            self.hide_job = self.after(MISMATCH_DELAY_MS, self.resolve)

    def resolve(self):
        self.hide_job = None
        self.game.check_cards()
        self.draw_cards()
        self.update_stats()
        if self.game.is_game_over():
            self.finish()

    def restart(self):
        self.cancel_jobs()
        self.game.restart()
        self.draw_cards()
        self.tick()

    def draw_cards(self):
        for (r, c), tile in self.tiles.items():
            tile.paint(self.game.board.get_card(r, c))

    def update_stats(self):
        game = self.game
        values = {
            "Time": self.format_time(game.elapsed_time()),
            "Attempts": game.attempts,
            "Matched": game.matched_pairs,
            "Left": game.remaining_pairs(),
            "Score": game.get_score(),
        }
        for key, value in values.items():
            self.stat_labels[key].config(text=value)

    def tick(self):
        self.update_stats()
        self.tick_job = self.after(200, self.tick)

    @staticmethod
    def format_time(seconds):
        minutes, secs = divmod(int(seconds), 60)
        return f"{minutes:02}:{secs:02}"

    # ---------- results ----------
    def finish(self):
        game = self.game
        result = {
            "name": game.player_name,
            "difficulty": game.difficulty.name,
            "attempts": game.attempts,
            "time": round(game.elapsed_time(), 2),
            "score": game.get_score(),
        }
        try:
            self.leaderboard.save(result)
        except OSError as error:
            messagebox.showwarning("Score not saved", str(error))
        self.show_results(result, game.difficulty)

    def show_results(self, result, level):
        self.new_screen()
        self.text(f"Well played, {result['name']}!", 24, bold=True)
        self.text(str(result["score"]), 60, GOLD, bold=True)
        self.text("Final score", 11, MUTED)
        self.text(f"Difficulty: {level.name.title()}\n"
                  f"Attempts: {result['attempts']}\n"
                  f"Time: {self.format_time(result['time'])}", 14)
        self.text("")
        self.button("Play again",
                    lambda: self.start_game(result["name"], level),
                    primary=True)
        self.button("Leaderboard", lambda: self.show_leaderboard(level))
        self.button("Main menu", self.show_menu)

    def show_leaderboard(self, level=Difficulty.EASY):
        self.new_screen()
        self.text("Leaderboard", 28, bold=True)
        tabs = self.row()
        for option in Difficulty:
            self.button(option.name.title(),
                        lambda o=option: self.show_leaderboard(o), tabs,
                        primary=option is level, width=10, side="left")

        message = "No games yet. Finish one to appear here."
        try:
            rows = [(rank, r["name"], r["attempts"],
                     self.format_time(r["time"]), r["score"])
                    for rank, r in enumerate(self.leaderboard.top(level), 1)]
        except (KeyError, TypeError, ValueError, OSError):
            rows = []
            message = "The score file is damaged. Delete scores.json."

        table = self.row()
        widths = (6, 20, 9, 8, 8)
        header = ("Rank", "Player", "Attempts", "Time", "Score")
        for r, values in enumerate([header] + rows):
            color = MUTED if r == 0 else GOLD if r == 1 else TEXT
            for c, value in enumerate(values):
                tk.Label(table, text=value, width=widths[c], pady=4,
                         bg=PANEL if r % 2 else BG, fg=color,
                         font=(FONT, 11, "bold" if r < 2 else "normal")
                         ).grid(row=r, column=c, sticky="ew")
        if not rows:
            self.text(message, 12, MUTED)
        self.button("Main menu", self.show_menu)