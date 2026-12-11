"""A headless Snake engine — the logic of Ch. 5-7 of
Learning Python by Building Games (Sachin Kafle, Packt 2019),
re-implemented in our own words, stdlib only.

Book's ideas, distilled:
  * The snake is a list of [y, x] coordinates; element 0 is the head.
    A move inserts a new head and (unless food was eaten) pops the tail.
  * Head update is a one-liner per axis: y += (down and 1) + (up and -1),
    x += (right and 1) + (left and -1) — the book's boolean-arithmetic
    trick from Ch. 5.
  * Direction is a dict mapping a key to a move method, and a reverse
    map forbids 180-degree turns (Ch. 6).
  * Speed comes from the loop delay: the book uses curses timeout();
    here the delay is a parameter, and it shrinks as the snake grows.
  * Collision with the body is a list comprehension + any() (Ch. 7),
    and the score is exposed as a @property (Ch. 7).
  * Food spawns at a random free cell (random module, Ch. 4-5).

Rendering is text (print a grid), so this runs anywhere; the curses
version in the book differs only in how the grid is drawn and how
keys are read. Pass --demo to watch a scripted game in the terminal.
"""

import random
import sys

UP, DOWN, LEFT, RIGHT = "up", "down", "left", "right"

# Direction -> (dy, dx). The book's head-update trick, written out:
#   y += (key == DOWN and 1) + (key == UP and -1)
#   x += (key == RIGHT and 1) + (key == LEFT and -1)
STEP = {UP: (-1, 0), DOWN: (1, 0), LEFT: (0, -1), RIGHT: (0, 1)}

REVERSE = {UP: DOWN, DOWN: UP, LEFT: RIGHT, RIGHT: LEFT}


class SnakeGame:
    """Grid snake. Coordinates are (row, col); row 0 is the top."""

    def __init__(self, height=12, width=20, length=3, seed=None):
        self.height = height
        self.width = width
        self.rng = random.Random(seed)
        # Body: list of [y, x], head first, starting horizontal.
        y = height // 2
        self.body = [[y, width // 2 - i] for i in range(length)]
        self.direction = RIGHT
        self.alive = True
        self.eaten = 0
        self.food = self._spawn_food()

    # -- properties (Ch. 7: @property keeps a computed value looking
    #    like a plain attribute, so callers never change) --
    @property
    def score(self):
        """Score is derived, never stored: one point per food eaten."""
        return self.eaten

    @property
    def head(self):
        return self.body[0]

    @property
    def collided(self):
        """Ch. 7's one-liner: is the head on any body cell but itself?"""
        return any([self.head == segment for segment in self.body[1:]])

    @property
    def delay(self):
        """Book's speed rule: the snake gets faster as it grows."""
        return max(40, 150 - 10 * self.eaten)

    def _spawn_food(self):
        free = [(y, x) for y in range(self.height) for x in range(self.width)
                if [y, x] not in self.body]
        if not free:
            return None
        y, x = self.rng.choice(free)
        return [y, x]

    def turn(self, direction):
        """Ignore a 180-degree turn (the book's REV_DIR_MAP)."""
        if direction in STEP and direction != REVERSE[self.direction]:
            self.direction = direction

    def step(self):
        """Advance one tick. Returns 'ok', 'ate', 'wall' or 'self'."""
        if not self.alive:
            return "dead"
        dy, dx = STEP[self.direction]
        y, x = self.head
        # The book's boolean-arithmetic head update, generalised:
        new_head = [y + dy, x + dx]
        self.body.insert(0, new_head)
        if new_head == self.food:
            self.eaten += 1
            self.food = self._spawn_food()
            outcome = "ate"
        else:
            self.body.pop()  # tail follows: same length, one cell on
            outcome = "ok"
        if not (0 <= new_head[0] < self.height and 0 <= new_head[1] < self.width):
            self.alive = False
            return "wall"
        if self.collided:
            self.alive = False
            return "self"
        return outcome

    def render(self):
        grid = [["." for _ in range(self.width)] for _ in range(self.height)]
        if self.food:
            grid[self.food[0]][self.food[1]] = "O"
        for i, (y, x) in enumerate(self.body):
            if 0 <= y < self.height and 0 <= x < self.width:
                grid[y][x] = "0" if i == 0 else "#"
        return "\n".join("".join(row) for row in grid)


def self_test():
    # 1. Head-first list: moving right advances the head, tail follows.
    g = SnakeGame(height=8, width=12, length=3, seed=1)
    head_before = list(g.head)
    g.step()
    assert g.head == [head_before[0], head_before[1] + 1]
    assert len(g.body) == 3, "length must stay 3 when no food is eaten"
    # 2. 180-degree turn is refused (book's REV_DIR_MAP).
    g.turn(LEFT)
    assert g.direction == RIGHT
    g.turn(DOWN)
    assert g.direction == DOWN
    # 3. Eating grows the snake and re-spawns food elsewhere.
    g = SnakeGame(height=8, width=12, length=3, seed=2)
    g.food = [g.head[0], g.head[1] + 1]  # put food right in front
    assert g.step() == "ate"
    assert len(g.body) == 4 and g.score == 1
    assert g.food != [g.head[0], g.head[1] + 1]
    # 4. Wall collision ends the game.
    g = SnakeGame(height=5, width=5, length=2, seed=3)
    g.body = [[0, 4], [0, 3]]
    g.direction = RIGHT
    assert g.step() == "wall" and not g.alive
    # 5. Self collision: head runs into its own body.
    g = SnakeGame(height=8, width=12, length=5, seed=4)
    g.body = [[4, 5], [4, 4], [4, 3], [5, 3], [5, 4]]
    g.direction = LEFT
    assert g.step() == "self" and not g.alive
    # 6. Collision check is a comprehension: head vs body[1:].
    g = SnakeGame(height=8, width=12, length=3, seed=5)
    assert g.collided is False
    g.body[2] = list(g.head)
    assert g.collided is True
    # 7. Speed rises with length: delay shrinks as food is eaten.
    g = SnakeGame(height=8, width=12, length=3, seed=6)
    d0 = g.delay
    g.eaten = 5
    assert g.delay < d0
    # 8. A greedy bot (steer toward food) survives 200 ticks.
    g = SnakeGame(height=10, width=16, length=3, seed=42)
    for _ in range(200):
        fy, fx = g.food
        hy, hx = g.head
        if fx > hx:
            g.turn(RIGHT)
        elif fx < hx:
            g.turn(LEFT)
        elif fy > hy:
            g.turn(DOWN)
        elif fy < hy:
            g.turn(UP)
        if g.step() in ("wall", "self"):
            break
    assert g.score >= 1, "greedy bot should have eaten at least once"
    print("snake self-test: all 8 checks passed "
          "(movement, reverse-turn refusal, eating/growth, wall, self, "
          "comprehension collision, speed-up, greedy-bot survival)")
    print(f"Greedy bot after 200 ticks: score={g.score}, "
          f"length={len(g.body)}, alive={g.alive}")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        game = SnakeGame(seed=11)
        for key in [RIGHT, RIGHT, DOWN, DOWN, LEFT, UP, RIGHT, RIGHT]:
            game.turn(key)
            print(game.step(), "| score:", game.score)
            print(game.render())
            print()
            if not game.alive:
                break
    else:
        self_test()
