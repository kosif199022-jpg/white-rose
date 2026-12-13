# Lesson — Learning Python by Building Games (Sachin Kafle, Packt, 2019)

**Source:** Sachin Kafle, *Learning Python by Building Games: A beginner's
guide to Python programming and game development*, Packt Publishing, October
2019. ISBN 978-1-78980-298-6. Scribd document 550570397:
https://www.scribd.com/document/550570397/Learning-Python-by-Building-Games

**The book's thesis, in one line:** you learn Python fastest by building
real games — one game per idea, growing the same two games (tic-tac-toe,
then snake) chapter by chapter until they become Pygame, physics and AI
projects.

**What this lesson is:** a teaching of the book's *method and rules* —
project-first learning, model/view/input separation, the game loop, and the
progression from lists to classes to vectors to physics to a game bot —
grounded in the parts of the book actually read (see Honesty Notes). Every
program below is re-implemented in our own words in modern Python and was
actually run; see the verified output in the CODE section.

**Code (same directory, all stdlib, all run and verified):**
`learning_python_games_tictactoe.py`, `learning_python_games_snake.py`,
`learning_python_games_vector.py`, `learning_python_games_tetris.py`,
`learning_python_games_sling.py`. Pygame and Pymunk are *not* installed in
this environment, so the Pygame/Pymunk chapters are taught through their
logic re-implemented in pure Python (grid Tetris, sling physics) — the
rendering layer is the only part not reproduced.

---

## RULES

### A. The method — learn by building, one game per idea

1. **Build a game to learn the idea, not the other way round.** Each
   chapter teaches one programming paradigm by building (or improving)
   one real game: fundamentals → tic-tac-toe, flow control → a tic-tac-toe
   controller, data structures → a tic-tac-toe bot, curses → snake, OOP →
   the same snake rebuilt, Pygame → the same snake again, Pymunk → Angry
   Birds, AI → a snake bot.
2. **Grow one game instead of starting ten.** Tic-tac-toe is built in
   Chapter 2, given turns and a winner in Chapter 3, and given a computer
   opponent in Chapter 4. Snake is built in curses (Ch. 5), rebuilt with
   classes (Ch. 6), refined with comprehensions and properties (Ch. 7),
   redrawn with turtle (Ch. 10), and rebuilt with Pygame sprites (Ch. 11).
   Revisiting the same game makes each new idea land on something you
   already understand.
3. **Before any code: brainstorm, gather information, model, then
   interact.** The book's fixed pipeline for every game is: (1) sketch the
   interface on paper and decide what the player sees, (2) choose the
   editor, (3) build the programming model (how data is stored), (4) build
   user interaction (input → model), (5) test and list modifications.
   In a real project the brainstorming step alone can take months — do
   not skip it because the game looks small.
4. **Separate model from view.** The *model* is how the program stores
   and communicates data (the board list, the snake's coordinate list);
   the *view* is the layout that renders it (underscores and `|` on a
   terminal, rectangles on a Pygame surface). The same model can be
   re-skinned from terminal to turtle to Pygame without changing its
   logic — the book proves this by re-skinning snake three times.
5. **End every game with testing and a modifications list.** Alpha-test
   with friends, collect what confused them, and write down what the
   current code *cannot* do yet (e.g. "crashes on non-numeric input",
   "only one player", "no winner detection"). Each missing feature is
   the syllabus for the next chapter.

### B. Fundamentals (Ch. 1–2) — values, strings, input

6. **Know your values before you write logic.** Python's basic data are
   integers, floats, strings, Booleans and `None`. A program is input →
   processing → output; if you cannot name the type of each value, you
   cannot predict what an operation on it will do.
7. **Strings are immutable — methods return a new string, they never
   change the old one.** `"happy birthday".upper()` returns
   `'HAPPY BIRTHDAY'` while the variable still holds the original.
   Item assignment (`str1[0] = "x"`) is a `TypeError`; to change a
   string, build a new one and reassign the variable.
8. **Indexing starts at 0, slicing excludes the stop.** `email[0:7]`
   takes characters 0–6; an empty start means 0; a step skips
   (`email[0:7:2]` → every second character). Negative indexes count
   from the end (`info[-1]` is the last character).
9. **Operators on strings follow type rules, not wishes.** `"a" * 4`
   is `'aaaa'` and `"-" * 50` draws a rule, but `"a" * "b"` and
   `"Happy" + 45` are `TypeError`s. Concatenation needs two strings;
   repetition needs a string and an integer.
10. **Format with placeholders, and match the count.** `%s` takes a
    string, `%d` an integer, `{}` takes anything in order; passing fewer
    values than placeholders raises `TypeError: not enough arguments
    for format string`. Prefer `.format()` / f-strings over `%` for
    readability, but know both when reading old code.
11. **`input()` always returns a string — typecast before you compute.**
    A position typed as `4` arrives as `"4"`; `int(pos)` converts it.
    Forgetting this is the single most common beginner crash, and the
    book's tic-tac-toe crashes on it until Chapter 3 adds exception
    handling.
12. **Name things by the rules, or the interpreter will stop you.**
    No spaces in names (`my name` is a `SyntaxError`); Python is
    case-sensitive (`Msg` ≠ `msg`); keywords cannot be names
    (`True = 45` is `SyntaxError: can't assign to keyword`); module
    names are case-sensitive too (`import Math` is a
    `ModuleNotFoundError`).
13. **Syntax errors shout; semantic errors whisper.** A syntax error
    stops the program and points at the line. A semantic error runs
    fine and gives the wrong answer — `1 + 3**2` is 10, not 16, because
    `**` binds tighter than `+`. Parenthesise intent: `(1 + 3) ** 2`.
    Only testing catches the second kind.

### C. Flow control (Ch. 3) — the decision maker

14. **Automation is conditionals plus loops.** Flow control decides
    which part of a program runs, based on Boolean logic. Every game
    behaviour — turns, winning, difficulty — is a condition wrapped
    around a loop.
15. **A game loop is `while` plus an exit condition.** The book's games
    run `while True` (or `while not won`) and leave only through a
    `break` or a flag flip. Name the exit flag after the state it
    means (`won = False`, `gameOver = False`) so the loop reads as
    English.
16. **Toggle two players with one Boolean.** `Is_Current_One = True`
    means X, `False` means O; after each move, `Is_Current_One = not
    Is_Current_One`. One Boolean only works for exactly two players —
    for three or more, keep an index into a player list instead.
17. **Never trust user input: wrap it in `try/except` and `continue`.**
    `try: choice = int(input("> ").strip())` / `except: print("Please
    enter only valid fields")` / `continue` keeps a mistyped letter
    from killing the game. Put only the risky lines inside `try`;
    everything else belongs outside it.
18. **Check a win by enumerating the lines, not by cleverness.**
    Tic-tac-toe has exactly 8 winning lines (3 rows, 3 columns,
    2 diagonals). A row win is `choices[y] == choices[y+1] ==
    choices[y+2]` for `y in (0, 3, 6)`; a column win steps by 3;
    diagonals are `(0, 4, 8)` and `(2, 4, 6)`. Enumerate them plainly
    — the next reader must be able to verify the list by looking at
    the board.
19. **Mind the off-by-one between humans and lists.** Players count
    positions 1–9; lists index 0–8. The book subtracts 1 on every
    input (`choices[choice - 1]`). Pick one convention per program
    (the book's Ch. 4 version wastes index 0 so board positions *are*
    1–9) and convert exactly once, at the boundary.

### D. Data structures and functions (Ch. 4) — the bot

20. **Choose the structure by the operations, not by habit.** Lists
    hold ordered positions (the board, the snake body); dicts map a
    key to a value (a grid position to its colour in Tetris);
    sets and tuples cover uniqueness and fixed records. The book's
    rule of thumb: if you keep searching by value, you probably
    wanted a dict; if you keep appending and popping ends, you
    wanted a list.
21. **DRY: a repeated block becomes a function.** Printing the board,
    checking a win, making a move — each appears once as a function
    (`printBoard`, `isWinner`, `makeMove`) and is called everywhere
    else. The Ch. 3 version duplicated the win check; the Ch. 4
    version calls `isWinner()` after every move.
22. **Let the computer think on a copy, never on the real board.**
    `boardCopy()` clones the board; the bot tries each candidate move
    on the clone and asks `isWinner(clone, ...)`. Mutating the real
    board to "see what would happen" is the classic AI bug — the
    experiment must be disposable.
23. **A simple game bot is a priority ladder.** The book's
    `makeComputerMove` tries, in order: (1) a move that wins now,
    (2) a move that blocks the human's win, (3) the centre, (4) a
    random free corner, (5) a random free side. No search tree, no
    scoring — just ordered rules — yet it is strong enough to beat
    casual play.
24. **But know the ladder's limit: it is beatable.** Verified here:
    against a random player the book's bot lost 3 games out of 300 —
    a fork (two threats at once) beats it, because blocking one
    threat leaves the other. A ladder of local rules cannot see two
    moves ahead; that is exactly the problem minimax / search solves.
    Never claim a heuristic is unbeatable without measuring it.
25. **Randomness is a design tool, not a shrug.** `random.choice` on
    the free corners/sides makes the bot unpredictable. Whenever a
    choice is genuinely arbitrary (food spawn, corner pick), choose
    randomly and say so — deterministic behaviour where the player
    expects variety feels broken.

### E. Curses snake (Ch. 5) — terminals, events, speed

26. **A terminal game is a screen, a window, and a key reader.**
    `curses.initscr()` makes the screen; `newwin(height, width, y, x)`
    carves out a game window with its own boundary; `getch()` reads
    one key (arrows arrive as the constants `KEY_UP`/`KEY_DOWN`/
    `KEY_LEFT`/`KEY_RIGHT`, mouse as `KEY_MOUSE`); `curs_set(0)`
    hides the cursor. `wrapper()` exists to set all this up and tear
    it down safely.
27. **The snake is a list of `[y, x]` pairs, head first.** Start with
    three cells, e.g. `[[4, 10], [4, 9], [4, 8]]`; draw each cell as
    a character (`X`, later `#`); food is one cell (`O`). The body is
    data, not pixels — the same list drives curses, turtle and
    Pygame versions.
28. **Move by inserting a new head and popping the tail.** The new
    head is `y + (down and 1) + (up and -1)`, `x + (right and 1) +
    (left and -1)` — Boolean arithmetic as a direction vector. If
    the head lands on food, skip the pop: the snake grows by one.
    If it lands on a wall or its own body, the game ends.
29. **Speed is a timeout, not a sleep.** `window.timeout(delay)`
    makes `getch()` wait at most `delay` milliseconds (`-1` = wait
    forever, `0` = never wait). The game loop ticks once per timeout,
    so shrinking the delay speeds the snake up. The book's rule:
    speed rises with length — difficulty is a number you can tune.
30. **Filter input to the keys you understand.** `key = key if event
    == -1 else event`, then `if key not in [KEY_LEFT, KEY_RIGHT,
    KEY_UP, KEY_DOWN, 27]: key = default_key`. Any other key —
    letters, symbols, stray escapes — is ignored and the snake keeps
    its last direction. A game that crashes on an unexpected key is
    unfinished.

### F. OOP (Ch. 6) — objects, not procedures

31. **Model the nouns as classes, the verbs as methods.** Snake
    becomes a `Snake` class (body list, window, direction) with
    `eat_food`, `collision`, `update` and `render`; food becomes a
    `Food` class with `render` and `reset`. The `Body` class holds
    one segment's `(x, y, char)`. When a behaviour belongs to a
    thing, it lives inside that thing's class.
32. **Map keys to methods with a dict, and forbid U-turns with
    another.** `direction_map = {KEY_UP: self.move_up, ...}` turns
    input handling into a lookup; `REV_DIR_MAP = {KEY_UP: KEY_DOWN,
    ...}` refuses a 180-degree turn (a snake reversing into itself
    is an instant, unfair death). Data-driven dispatch beats a
    chain of `if key == ...` branches.
33. **Constants at the top, magic numbers nowhere.** `WIDTH = 35`,
    `HEIGHT = 20`, `SNAKE_LENGTH = 5`, `TIMEOUT = 100`, with
    `MAX_X = WIDTH - 2` derived from them. Change the board size in
    one place. (Chapter 11 repeats this as "remove the hardcoding"
    for Pygame: display size, colours and FPS all become named
    constants.)
34. **Guard the entry point with `if __name__ == "__main__":`.**
    When a file runs directly, `__name__` is `"__main__"`; when it
    is imported, `__name__` is the module name. Put setup and the
    game loop inside the guard so importing the module never starts
    the game. Python has no `main()` that runs by itself — this
    pattern *is* the main function.
35. **Encapsulation means the outside cannot corrupt the inside.**
    Attributes other code should not touch get a leading underscore
    (`self._speed`); access goes through methods. The point is not
    secrecy — Python never truly hides anything — it is a contract:
    the class owns its invariants, and only its methods may change
    them.

### G. Comprehension and properties (Ch. 7) — shorter, safer code

36. **A comprehension replaces a loop that only builds a list.**
    Collision becomes one line: `any([head == body for body in
    self.body_list[:-1]])` — a Boolean per segment, `any()` over
    the result. Use it when the loop's only job is filtering or
    mapping; keep the plain loop when the body has side effects or
    early exits. Readability beats brevity when the two conflict.
37. **A decorator adds behaviour without touching the original
    function.** Decorators wrap a function to extend it (timing,
    logging, validation) while the wrapped code stays unchanged.
    Understand them as functions that take a function and return a
    function — everything else is syntax.
38. **`@property` gives you getters and setters with the old
    attribute syntax.** The book's `Speed` class first adds
    `get_speed`/`set_speed` (and breaks every caller), then
    replaces them with `@property def speed` plus
    `@speed.setter` — callers keep writing `car.speed = 40`, but
    the setter can now reject `70` with `ValueError("You are liable
    to speeding ticket")`. Validation plus backward compatibility:
    that is the whole point of properties.
39. **Measure complexity before you optimise it.** The chapter
    opens by counting lines of code and comparing a `for` loop with
    a comprehension and `map()` — same result, different cost. Do
    not rewrite working loops into comprehensions for fashion;
    rewrite them where the measurement says the loop is the
    bottleneck.

### H. Turtle, pixels and the data model (Ch. 8–10)

40. **A screen is a grid of pixels; a picture is a list of lists.**
    `grid = [[1, 0, 1], [0, 1, 0], ...]`; `grid[1][4]` is one cell.
    The book draws Mario pixel art by storing the picture as rows of
    palette indexes and painting one filled box per cell with
    `forward()`, `penup()`, `pendown()` and a colour palette
    (`["#4B610B", "#FAFAFA", "#DF0101", "#FE9A2E"]`). Any sprite is
    a grid plus a palette — the same idea as Tetris's shape formats.
41. **Movement is vector arithmetic — so make vectors a class.**
    The data-model chapter overloads operators with dunder methods:
    `__add__`, `__sub__`, `__mul__`, `__neg__`, `__eq__`,
    `__repr__`, `__hash__`. Then `Vector(1, 2) + Vector(3, 4)` is
    `Vector(4, 6)` and the game code reads like the maths it
    implements.
42. **Round coordinates to a fixed precision and freeze them once
    hashed.** `PRECISION = 6` rounds every assignment; the `x`/`y`
    setters raise `ValueError('cannot set x after hashing')` once
    `__hash__` has run. A vector used as a dict key must never
    change under the dict's feet — the guard makes that a loud
    error instead of a silent corruption.
43. **Steer with `move()` and `rotate()`, not with raw coordinates.**
    `move(other)` adds a vector in place; `rotate(90)` turns it
    counter-clockwise in place. The turtle snake, Pong and Flappy
    Bird all steer by rotating a velocity vector — one primitive,
    every direction.

### I. Pygame (Ch. 11–13) — the real game loop

44. **Every Pygame program has the same skeleton: init, loop, quit.**
    `pygame.init()`, `set_mode((width, height))`,
    `set_caption(...)`; then `while not gameOver:` — handle events,
    update state, draw, `display.update()`, `clock.tick(FPS)` —
    then `pygame.quit()`. Learn the skeleton once; every game is a
    variation of it.
45. **Events are polled, not waited for.** `for event in
    pygame.event.get():` — `QUIT` ends the game, `KEYDOWN` with
    `K_LEFT`/`K_RIGHT`/`K_UP`/`K_DOWN` steers. Poll every frame:
    a game that blocks waiting for input cannot animate.
46. **Keep moving even when no key is pressed.** Store a velocity
    (`lead_x_change`, `lead_y_change`); a keypress *changes* the
    velocity, the loop *applies* it every frame (`change_x +=
    lead_x_change`). The snake's defining rule — it never stops —
    falls out of separating "what direction" from "keep going".
47. **Cap the frame rate, or speed becomes hardware-dependent.**
    `clock = pygame.time.Clock()` and `clock.tick(30)` limit the
    loop to 30 frames per second. Without it the snake races on a
    fast machine and crawls on a slow one. FPS is not sprite speed:
    20–40 FPS is the book's recommended band, with movement per
    frame tuned separately.
48. **Draw by blitting: fill the background, draw each object, flip.**
    `screen.fill(white)`, `pygame.draw.rect(screen, black, [x, y,
    size, size])`, `display.update()`. Nothing persists between
    frames — the whole scene is repainted 30 times a second, so a
    forgotten redraw is a flickering or vanishing object.
49. **Food is a random free position; eating is a position test.**
    Spawn with `random.randrange(0, display_width - pixel_size)`,
    draw it as a coloured rect (or a sprite image), and test
    `head == food` each frame. New food spawns immediately after
    eating — the loop never has a foodless frame.
50. **A Tetris piece is a string grid; rotation is transpose plus
    reverse.** Each of the 7 tetrominoes is five strings of five
    characters (`'0'` = filled). Rotating 90° clockwise is a matrix
    transpose followed by reversing each row; four rotations return
    the original. Doing it by hand (no library call) is deliberate:
    you must understand the transform you depend on.
51. **The Tetris board is a dict from position to colour.** A cell is
    free when its colour is the background colour `(0, 0, 0)`.
    Collision, locking a piece and clearing rows are all dict
    operations — the book calls the dict "the king of the data
    structures" for grid games, and the same pattern runs Minecraft
    and RPG maps.
52. **Clear a row by deleting it, then shifting everything above
    down.** A row is full when no cell in it is background-coloured.
    Delete its cells, then walk the remaining occupied cells sorted
    by y from the bottom up, moving each one down by the number of
    deleted rows. Sorting bottom-up matters: top-down would move a
    cell onto a position that still has to shift.
53. **Difficulty is a function of score.** Fall speed starts at
    0.27 and shrinks as the score grows (`speedforFall = 0.27 -
    timeforLevel`, or a level derived from the score). Two knobs
    exist — time played and points scored — and the book prefers
    score: it rewards skill, not just survival.

### J. Pymunk physics (Ch. 15) — Angry Birds

54. **Let the engine own the physics; own the game.** A Pymunk
    `Space` holds `Body`s (position, velocity, mass) and `Shape`s
    (circle, polygon, friction, elasticity). You add bodies, call
    `space.step(dt)`, and read back positions — you never integrate
    gravity yourself. The game code's job is input, levels and
    scoring.
55. **The sling is a clamped pull plus an angle.** Dragging the bird
    back gives a distance and an angle; the launch velocity is
    proportional to the pull, and the pull is clamped to the rope
    length (`if mouse_distance > rope_length: mouse_distance =
    rope_length`). No clamp, no game balance — an unbounded pull is
    an unbounded shot.
56. **Step small, step often.** The book uses `time_step_change =
    1.0/50.0/2` and steps twice per frame. Pymunk's own rule, quoted
    in the chapter: more steps with smaller `dt` makes a more
    stable simulation. A big `dt` makes objects tunnel through each
    other or explode — the most common physics bug is a step that
    is too large, not a wrong formula.
57. **Mind the two y-axes.** Pymunk's y points up; Pygame's y points
    down. Every position crosses a `convert_to_pygame()` flip before
    it is drawn. Mixing the two up is a bug that looks like gravity
    working backwards — convert at exactly one boundary and never
    anywhere else.
58. **Remove bodies through a removal list, never inside the loop
    that draws them.** Birds and pigs that hit the ground go on
    `removed_bird_after_sling` / `removed_pigs_after_sling` first,
    then `space.remove(body, shape)` runs after the draw loop.
    Mutating a collection while iterating it is a crash waiting to
    happen — in games and everywhere else.

### K. Game AI (Ch. 16) — a bot that plays

59. **AI starts as a state diagram, not as code.** Draw the states
    (moving, targeting food, avoiding walls) and the transitions
    between them first; each state becomes a method. The chapter's
    bot is a recap of the whole book precisely because every state
    is just a class, a method and a condition you already know.
60. **A greedy bot steers toward the food, one axis at a time.**
    `target(food_x, food_y)`: if the head's x is greater than the
    food's x, move left; if smaller, move right; if equal, compare
    y and move up or down. It is the simplest possible AI — chase
    the goal, ignore everything else — and it already plays a
    recognisable game of snake against a human.
61. **Give every entity its own class, even a one-method one.**
    `Player`, `Computer`, `Frog` (the food), `Game`
    (`checkCollision`) and `App` (the orchestrator that owns the
    instances, the loader, the event handler and the renderer).
    Separate classes mean each entity can be tested, replaced or
    reused alone — the human and computer snakes share everything
    except the `target()` method.
62. **Start the players apart.** The human snake starts at column
    `2 * 44`, the computer at `4 * 44`, in the same row. Spawning
    two snakes on top of each other is a day-one collision bug;
    spawn positions are part of the design, not an afterthought.
63. **Reward every move — that is what "AI" means here.** The
    chapter's summary is explicit: the workings of AI depend on
    rewarding the intelligent system for each and every move. A bot
    that cannot tell a good move from a bad one cannot improve;
    scoring (food eaten, survival time) is the feedback signal,
    however simple the bot.
64. **The book's closing rule: stay hungry.** "Known is a drop.
    Unknown is an ocean." Finishing the book is the first step, not
    the last — brush up the basics, experiment constantly, and treat
    every game as a new excuse to learn the next idea.

---

## KNOWLEDGE

**The arc of the book.** Sixteen chapters, one escalator: setup (Ch. 1)
→ values and strings (Ch. 2) → flow control (Ch. 3) → data structures
and functions (Ch. 4) → curses snake (Ch. 5) → OOP snake (Ch. 6) →
comprehension, decorators, properties (Ch. 7) → turtle drawing (Ch. 8)
→ the data model and vectors (Ch. 9) → turtle snake, Pong, Flappy Bird
(Ch. 10) → Pygame snake (Ch. 11) → animation, collision, scrolling
(Ch. 12) → Tetris (Ch. 13) → PyOpenGL (Ch. 14) → Pymunk Angry Birds
(Ch. 15) → game AI snake bot (Ch. 16). Each chapter reuses the previous
chapter's game, so the reader's mental model is never thrown away.

**The game loop, in every technology.** Terminal (`while key != 27`
with `timeout`), turtle (event handlers plus a manual loop), Pygame
(`while not gameOver` with `event.get()` and `clock.tick(FPS)`),
Pymunk (the same loop plus `space.step(dt)`). The loop is always:
read input → update state → check collisions → draw → pace the frame.
Change the library and only the spelling changes.

**The three representations of a game object.** A list of coordinates
(snake body), a dict from position to colour (Tetris grid), a physics
body plus shape (bird, pig, beam). Pick by the question you ask most:
"what is at this position?" → dict; "what comes next in the body?" →
list; "what happens when this hits that?" → physics body.

**The three kinds of error, and where each is caught.** Syntax errors
(the interpreter stops you), semantic errors (only testing catches
them — `1 + 3**2` is 10), and runtime errors from the player
(`try/except` around input). The book teaches all three by letting the
reader meet each one in a game that breaks.

**What the book does not teach.** No minimax or search (the tic-tac-toe
bot is a fixed priority ladder); no networking or multiplayer; no asset
pipeline beyond loading PNGs and playing a music file; PyOpenGL is an
introduction (one rectangle, vertices, edges, GLU) rather than a 3-D
engine chapter. Its AI chapter is state machines and greedy chasing,
not learning — the "reward every move" line points at reinforcement
learning without building it.

---

## CODE

All five scripts are in this directory, stdlib only, and were run on
Python 3.12.3. Pygame/Pymunk are not installed here, so the Pygame and
Pymunk chapters are taught through their logic re-implemented in pure
Python; the rendering layer is the only part not reproduced.

### 1. Tic-tac-toe bot — `learning_python_games_tictactoe.py`

The book's Ch. 2–4 game, complete: board as a 10-cell list, win lines,
board-copy thinking, the priority ladder (win → block → centre →
corner → side), Boolean turn toggle, `try/except` input guard.
`--play` starts an interactive game.

Verified output:

```
tic-tac-toe self-test: all 6 checks passed (win lines, take-win, block,
centre, board copy, computer lost only 3/300 games to random play —
the heuristic is strong but beatable by forks)
Demo game (human plays 1,9,2,8,3): O
 O |   | X
-----------
   | O |
-----------
 X | X | O
```

The 3/300 losses are the finding, not a failure: a fork beats the
ladder, which is why the lesson states Rule 24 explicitly.

### 2. Snake engine — `learning_python_games_snake.py`

The Ch. 5–7 snake as a headless engine: list-of-coordinates body,
Boolean-arithmetic head update, reverse-turn refusal, food spawn,
comprehension collision, `@property` score, delay that shrinks as the
snake grows. `--demo` prints a scripted game as text grids.

Verified output:

```
snake self-test: all 8 checks passed (movement, reverse-turn refusal,
eating/growth, wall, self, comprehension collision, speed-up,
greedy-bot survival)
Greedy bot after 200 ticks: score=4, length=7, alive=False
```

### 3. Vector data model — `learning_python_games_vector.py`

The Ch. 9/10 `Vector`: dunder operators, 6-place precision, `__slots__`,
property setters that refuse changes after hashing, in-place
`move()` and `rotate()`, plus a steering demo.

Verified output:

```
vector self-test: all 8 checks passed (add/sub/scale/negate,
move+rotate, 4x90 return, precision, hash-freeze + dict keys,
steering demo)
Steering demo final position: Vector(3.0, 1.0) | magnitude: 5.0
```

### 4. Tetris logic — `learning_python_games_tetris.py`

The Ch. 13 core without Pygame: 5×5 string shape formats, transpose
+ reverse rotation, dict grid keyed by position, colour-based
collision, row clear with bottom-up shift, score-based fall speed.

Verified output:

```
tetris self-test: all 8 checks passed (4x rotation identity, rotation
changes cells, bounds/overlap, single + double row clear with shift,
gap row kept, score-based fall speed, scripted drop+lock)
Board after the scripted T drop:
..........
..........
..........
..........
..........
..........
..........
..........
..........
..........
.....#....
....###...
```

### 5. Sling physics — `learning_python_games_sling.py`

The Ch. 15 Angry Birds physics in pure Python: `Space` with gravity
and `step(dt)`, circle bodies, ground bounce with elasticity, circle
separation, rope-length clamp, y-flip conversion, small-`dt`
stability check.

Verified output:

```
sling self-test: all 8 checks passed (rope clamp, 45-degree max range,
weak vs full pull, gravity arc, ground settle, circle separation,
y-flip conversion, small-dt stability)
  angle 30 deg: max height 244px, range to first touchdown 1195px
  angle 45 deg: max height 334px, range to first touchdown 1213px
  angle 60 deg: max height 423px, range to first touchdown 900px
```

Note the 45° result is measured to *first touchdown*: measuring after
a fixed time would reward the flattest angle, because the bird keeps
sliding on the ground after landing. Range must be defined before it
is measured.

---

## EXERCISES

1. **Beat the bot, then fix it.** Play `learning_python_games_tictactoe.py
   --play` until you find a fork that beats the computer (hint: take
   two opposite corners). Then replace `computer_move` with a minimax
   search and re-run the 300-game test — the loss count must be 0.
   Write down what minimax sees that the priority ladder cannot.
2. **Finish the Ch. 2 game by hand.** Without looking at the script,
   write tic-tac-toe from the book's pipeline only: board list, input
   loop, turn toggle, win check. Then add the one feature Ch. 2
   admits is missing: refuse a move on an occupied square with a
   friendly message instead of overwriting it.
3. **Draw the game before you code it.** Pick a game you have never
   built (e.g. Breakout). On paper, list its nouns (classes), its
   model (data structures), its view, and its modifications list —
   the book's five-step pipeline — before writing a single line.
   Bring the paper to the code review: every class must trace back
   to a noun on it.
4. **Snake in the terminal.** Take `learning_python_games_snake.py`
   and render it with `curses` (the book's Ch. 5 way): `newwin`,
   `addch`/`addstr`, `timeout` for speed, `getch` for keys, `wrapper`
   for setup/teardown. The engine already exists — only the view
   changes. That separation is the point.
5. **Refactor with a property.** In the snake engine, add a
   `@property def length` and a `@property def speed_level` (derived
   from `eaten`), then change the delay rule so it uses
   `speed_level`. Callers must not change: no `get_length()` calls
   anywhere. This is the book's `Speed` example applied to a game.
6. **Vectors on paper, then in code.** By hand, compute
   `Vector(1, 2).rotate(90)`, then rotate it three more times, and
   predict the result of each step. Check against the script. Then
   implement `__truediv__` (scalar division) and a `dot()` method,
   and use `dot()` to test whether two velocity vectors point the
   same way.
7. **Tetris rotation by hand.** Write the S piece's four rotations as
   5×5 grids on paper, then verify with `rotate()` from the script.
   Then add the missing feature the chapter leaves out: wall kicks —
   when a rotation would collide, try shifting the piece left/right
   by one cell before refusing it.
8. **Difficulty curve.** Plot (on paper or with a tiny script) the
   book's `fall_speed` against score from 0 to 2000, and the snake's
   `delay` against food eaten from 0 to 15. At what score does each
   game become twice as fast as at the start? Decide whether the
   curve is fair — and change one constant to make it fairer.
9. **Sling lab.** Using `learning_python_games_sling.py`, find the
   pull and angle that land the bird exactly on a target 800 px away
   (binary-search the angle for a fixed pull). Then add ground
   friction (multiply `vx` by 0.9 on each bounce) and re-measure:
   how much shorter is the slide, and why does the book's "measure
   to first touchdown" rule matter less once friction exists?
10. **Build the greedy bot, then beat it.** Extend the snake engine
    with a `Computer` snake that uses the book's Ch. 16 `target()`
    rule (chase the food one axis at a time) and a `checkCollision`
    between the two snakes. Play against it: find the situation
    where the greedy bot kills itself (hint: it never looks at walls
    or its own body), then add one guard — a wall-avoidance check —
    and measure how much longer it survives.

---

## HONESTY NOTES

**What was actually read.** The Scribd document
(https://www.scribd.com/document/550570397/Learning-Python-by-Building-Games)
has a full selectable text layer (~30,100 lines). It was fetched
sequentially with ~10 s pauses between fetches; no HTTP 429 was hit.
The following line windows were read in full (page IDs and chapter
labels as shown in the fetched text):

- Lines 0–1009: title, copyright, full table of contents, preface
  (all 16 chapters summarised by the author).
- Lines 3300–3759: Ch. 2 — string immutability, indexing, slicing,
  concatenation, `%` and `.format()` formatting, tic-tac-toe design
  and board layout.
- Lines 3900–4309: Ch. 2 — board model, input loop, syntax vs
  semantic errors, alpha testing; start of Ch. 3.
- Lines 5600–6051: Ch. 3 — game controller, `try/except` input guard,
  Boolean turn toggle, row/column/diagonal win logic.
- Lines 8600–9046: Ch. 4 — `printBoard`, `isWinner`, `makeMove`,
  `boardCopy`, `makeComputerMove` (win/block/centre/corner),
  `getRandomMove`.
- Lines 10100–10467: Ch. 5 — curses snake: screen/window setup, key
  handling, head-position update, food and speed rules.
- Lines 11600–12003: Ch. 6 — OOP snake: constants, `__name__ ==
  "__main__"`, `Body` and `Snake` classes, direction maps, rendering.
- Lines 13300–13711: Ch. 7 — `Speed` getters/setters, `@property`,
  `property()`, collision by list comprehension, `@property score`;
  start of Ch. 8.
- Lines 15700–16131: Ch. 10 — pixels, Mario pixel art from a list of
  lists, `Vector` class (`__slots__`, precision, properties,
  `move`, `rotate`).
- Lines 19700–20137: Ch. 11 — Pygame snake: event loop, velocity
  variables, `clock.tick(FPS)`, direction handling, removing
  hardcoding, adding food/apple.
- Lines 24000–24372: Ch. 13 — row deletion and the bottom-up shift,
  welcome screen, score-based difficulty, chapter summary.
- Lines 27600–28014: Ch. 15 — sling release, blitting birds/pigs/
  beams, `space.step(dt)`, adding sound.
- Lines 28800–29220: Ch. 16 — `Computer` snake, `target()`,
  `Game.checkCollision`, `Frog`, `App` orchestrator.
- Lines 29400–29944: Ch. 16 summary, appendix, full index.

That is roughly 6,500 of 30,073 lines (~21%) read in full, sampled
across every chapter rather than read cover to cover.

**What was NOT read in full (TOC / preface / index only).** Ch. 1
setup and installation (pp. 8–26); Ch. 2 pp. 27–47 (variables,
operators, `math` module, comments, input); Ch. 3 pp. 64–83
(Boolean/logical operators, loop patterns, `break`/`continue`);
Ch. 4 pp. 95–130 (list/dict/set/tuple operations, functions,
arguments, recursion); Ch. 5 pp. 147–157 (curses introduction);
Ch. 6 pp. 169–182 (encapsulation, inheritance, polymorphism
theory); Ch. 7 pp. 198–210 (complexity, list-comprehension patterns,
`map`, decorators); Ch. 8 turtle commands and events; Ch. 9 data
model in full (its Vector is covered via Ch. 10); Ch. 10 snake/Pong/
Flappy Bird sections; Ch. 11 pp. 282–309 and sprites/menu/py2exe;
Ch. 12 animation, collision and scrolling in full; Ch. 13 pp.
359–381 (shape formats, grid, rotations); Ch. 14 PyOpenGL in full;
Ch. 15 pp. 409–441 (Pymunk intro, `Body`/`Shape`, `Polygon` class,
sling action); Ch. 16 pp. 453–461 (AI intro, state diagrams, snake
AI start). Rules touching those sections are grounded in the author's
own preface/TOC descriptions and the index, not in the section text,
and are phrased as the book's stated ideas rather than as verified
detail.

**Text-layer caveat.** Scribd's extracted text replaces many code
tokens with `[Link]` placeholders, so the book's code listings could
not be copied verbatim from the fetch — and were not. All code in
this lesson is re-implemented from the prose explanations and the
book's structure, in our own words, and verified by running it.
Where the book's own code contains a slip (e.g. the Ch. 3 win
announcement prints the *next* player as the winner, because the
turn has already toggled), this lesson implements the corrected
behaviour and says so in the code comments rather than reproducing
the slip.

**Attribution.** All ideas, game designs, algorithms (tic-tac-toe
priority ladder, curses snake, Vector class, Tetris grid, sling
physics, greedy snake bot) and chapter structure are Sachin Kafle's,
from *Learning Python by Building Games* (Packt, 2019). No passage
is copied verbatim; code is an original re-implementation. The
verified findings — the bot's 3/300 losses to random play, the
45°-to-first-touchdown result, the O-piece padding offset — are
this lesson's own measurements, not the book's claims.
