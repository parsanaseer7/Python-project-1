"""Snake game in a single file. Uses only tkinter, which ships with Python.

Run it with:  python snake.py

Controls
    Arrow keys or WASD   steer
    Space                start / pause / play again
    P                    pause
    R                    restart
    Esc                  quit
"""

import random
import tkinter as tk

CELL = 24          # pixels per grid cell
COLS = 20
ROWS = 20
WIDTH = CELL * COLS
HEIGHT = CELL * ROWS

START_DELAY = 140  # milliseconds between moves at the start
MIN_DELAY = 70     # the fastest the snake will ever go
SPEED_STEP = 3     # milliseconds shaved off per food eaten

BG = "#0b0a1a"
GRID = "#1c1838"
HEAD = "#ff4fa3"
TAIL = "#7a5cff"
FOOD = "#35e0ff"
TEXT = "#ece9ff"
MUTED = "#9a96c8"
PANEL = "#14122e"

KEYS = {
    "Up": (0, -1), "Down": (0, 1), "Left": (-1, 0), "Right": (1, 0),
    "w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0),
}


def hex_to_rgb(color):
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def blend(c1, c2, t):
    """Return a colour t of the way from c1 to c2 (t between 0 and 1)."""
    a, b = hex_to_rgb(c1), hex_to_rgb(c2)
    return "#%02x%02x%02x" % tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class SnakeGame:
    def __init__(self, root):
        self.root = root
        root.title("Snake")
        root.resizable(False, False)
        root.configure(bg=BG)

        self.best = 0
        self.job = None
        self.state = "ready"  # ready | playing | paused | over | won

        bar = tk.Frame(root, bg=BG)
        bar.pack(fill="x", padx=12, pady=(10, 6))
        self.score_var = tk.StringVar()
        self.best_var = tk.StringVar()
        tk.Label(bar, textvariable=self.score_var, bg=BG, fg=HEAD,
                 font=("Courier New", 14, "bold")).pack(side="left")
        tk.Label(bar, textvariable=self.best_var, bg=BG, fg=MUTED,
                 font=("Courier New", 14)).pack(side="right")

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg=BG,
                                highlightthickness=2, highlightbackground=GRID)
        self.canvas.pack(padx=12, pady=(0, 12))

        root.bind("<Key>", self.on_key)
        self.reset()

    # ----- game state -------------------------------------------------

    def reset(self):
        self.cancel_tick()
        self.snake = [(COLS // 2, ROWS // 2), (COLS // 2 - 1, ROWS // 2), (COLS // 2 - 2, ROWS // 2)]
        self.direction = (1, 0)
        self.queue = []
        self.score = 0
        self.delay = START_DELAY
        self.place_food()
        self.state = "ready"
        self.update_labels()
        self.draw()

    def place_food(self):
        taken = set(self.snake)
        free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in taken]
        self.food = random.choice(free) if free else None

    def update_labels(self):
        self.score_var.set("SCORE %d" % self.score)
        self.best_var.set("BEST %d" % max(self.best, self.score))

    def cancel_tick(self):
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

    def schedule_tick(self):
        self.cancel_tick()
        self.job = self.root.after(self.delay, self.tick)

    def start(self):
        self.state = "playing"
        self.schedule_tick()
        self.draw()

    def pause(self):
        if self.state == "playing":
            self.state = "paused"
            self.cancel_tick()
            self.draw()

    def finish(self, state):
        self.state = state
        self.cancel_tick()
        self.best = max(self.best, self.score)
        self.update_labels()
        self.draw()

    def tick(self):
        self.job = None
        if self.state != "playing":
            return

        if self.queue:
            self.direction = self.queue.pop(0)
        dx, dy = self.direction
        head_x, head_y = self.snake[0]
        new = (head_x + dx, head_y + dy)

        # Hitting a wall ends the game.
        if not (0 <= new[0] < COLS and 0 <= new[1] < ROWS):
            self.finish("over")
            return

        eating = new == self.food
        # The tail cell frees up this move unless the snake is growing.
        body = self.snake if eating else self.snake[:-1]
        if new in body:
            self.finish("over")
            return

        self.snake.insert(0, new)
        if eating:
            self.score += 10
            self.delay = max(MIN_DELAY, self.delay - SPEED_STEP)
            self.place_food()
            if self.food is None:
                self.finish("won")
                return
        else:
            self.snake.pop()

        self.update_labels()
        self.draw()
        self.schedule_tick()

    # ----- input ------------------------------------------------------

    def steer(self, dx, dy):
        if self.state not in ("ready", "playing"):
            return
        last = self.queue[-1] if self.queue else self.direction
        opposite = (dx, dy) == (-last[0], -last[1])
        same = (dx, dy) == last
        if not opposite and not same and len(self.queue) < 2:
            self.queue.append((dx, dy))
        if self.state == "ready":
            self.start()

    def primary(self):
        if self.state in ("ready", "paused"):
            self.start()
        elif self.state == "playing":
            self.pause()
        else:
            self.reset()
            self.start()

    def on_key(self, event):
        key = event.keysym
        if len(key) == 1:
            key = key.lower()
        if key in KEYS:
            self.steer(*KEYS[key])
        elif key == "space":
            self.primary()
        elif key == "p":
            self.pause()
        elif key == "r":
            self.reset()
        elif key == "Escape":
            self.root.destroy()

    # ----- drawing ----------------------------------------------------

    def draw(self):
        c = self.canvas
        c.delete("all")

        for i in range(1, COLS):
            c.create_line(i * CELL, 0, i * CELL, HEIGHT, fill=GRID)
        for i in range(1, ROWS):
            c.create_line(0, i * CELL, WIDTH, i * CELL, fill=GRID)

        if self.food:
            fx, fy = self.food
            pad = CELL * 0.2
            c.create_oval(fx * CELL + pad, fy * CELL + pad,
                          (fx + 1) * CELL - pad, (fy + 1) * CELL - pad,
                          fill=FOOD, outline="")

        length = len(self.snake)
        inset = 2
        for i in range(length - 1, -1, -1):
            x, y = self.snake[i]
            t = i / (length - 1) if length > 1 else 0
            c.create_rectangle(x * CELL + inset, y * CELL + inset,
                               (x + 1) * CELL - inset, (y + 1) * CELL - inset,
                               fill=blend(HEAD, TAIL, t), outline="")

        self.draw_eyes()
        if self.state != "playing":
            self.draw_overlay()

    def draw_eyes(self):
        hx, hy = self.snake[0]
        cx, cy = (hx + 0.5) * CELL, (hy + 0.5) * CELL
        dx, dy = self.direction
        px, py = -dy, dx  # perpendicular to the direction of travel
        for side in (-1, 1):
            ex = cx + dx * CELL * 0.16 + px * side * CELL * 0.2
            ey = cy + dy * CELL * 0.16 + py * side * CELL * 0.2
            r = CELL * 0.07
            self.canvas.create_oval(ex - r, ey - r, ex + r, ey + r, fill=BG, outline="")

    def draw_overlay(self):
        titles = {
            "ready": ("SNAKE", "Arrow keys or WASD to start"),
            "paused": ("PAUSED", "Press Space to resume"),
            "over": ("GAME OVER", "Score %d  -  Space to play again" % self.score),
            "won": ("YOU WIN", "Board full  -  Space to play again"),
        }
        title, hint = titles[self.state]
        c = self.canvas
        mid_x, mid_y = WIDTH // 2, HEIGHT // 2
        c.create_rectangle(mid_x - 190, mid_y - 52, mid_x + 190, mid_y + 52,
                           fill=PANEL, outline=GRID, width=2)
        c.create_text(mid_x, mid_y - 16, text=title, fill=FOOD,
                      font=("Courier New", 22, "bold"))
        c.create_text(mid_x, mid_y + 20, text=hint, fill=MUTED,
                      font=("Courier New", 11))


def main():
    root = tk.Tk()
    SnakeGame(root)
    root.mainloop()


if __name__ == "__main__":
    main()
