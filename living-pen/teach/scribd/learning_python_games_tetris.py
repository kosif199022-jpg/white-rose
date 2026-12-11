"""Tetris core logic — Ch. 13 of
Learning Python by Building Games (Sachin Kafle, Packt 2019),
re-implemented in our own words, stdlib only (no pygame needed
to test the logic; pygame only draws it).

Book's ideas, distilled:
  * Each tetromino is a *shape format*: a list of 5x5 strings, one
    string per rotation, where '0' marks a filled cell.
  * The grid is a dict: (x, y) position -> colour. A cell is free if
    its colour is the background colour (black, (0,0,0)) — the book
    detects collisions by comparing colours, not by a separate mask.
  * Rotation is a matrix transpose + row reversal applied to the
    shape's string grid ("convert the shape format").
  * Clearing rows: scan each row; a row with no background-coloured
    cell is full, so delete its cells, then shift every occupied cell
    above it down by the number of deleted rows (sorted by y, from
    the bottom up, so the shift never overwrites a cell it still
    needs to move).
  * Difficulty rises with score: fall speed = base - level, where
    the level grows with the score.

Run: python3 learning_python_games_tetris.py
"""

# Shape formats: 5x5 string grids, '.' empty, '0' filled.
SHAPES = {
    "S": [".....",
          ".....",
          "..00.",
          ".00..",
          "....."],
    "Z": [".....",
          ".....",
          ".00..",
          "..00.",
          "....."],
    "I": ["..0..",
          "..0..",
          "..0..",
          "..0..",
          "....."],
    "O": [".....",
          ".....",
          ".00..",
          ".00..",
          "....."],
    "J": [".....",
          ".0...",
          ".000.",
          ".....",
          "....."],
    "L": [".....",
          "...0.",
          ".000.",
          ".....",
          "....."],
    "T": [".....",
          "..0..",
          ".000.",
          ".....",
          "....."],
}

COLORS = {
    "S": (0, 255, 0), "Z": (255, 0, 0), "I": (0, 255, 255),
    "O": (255, 255, 0), "J": (255, 165, 0), "L": (0, 0, 255),
    "T": (128, 0, 128),
}
BACKGROUND = (0, 0, 0)
GRID_WIDTH, GRID_HEIGHT = 10, 20


def rotate(shape):
    """Rotate a 5x5 string grid 90 degrees clockwise.

    Transpose, then reverse each row: the book's rotation, done by
    hand instead of a library call (the book stresses doing it
    yourself so the transform is understood, not just used).
    """
    transposed = ["".join(row[i] for row in shape) for i in range(5)]
    return [row[::-1] for row in transposed]


def cells_of(shape, offset_x=0, offset_y=0):
    """(x, y) positions of the filled cells of a shape format."""
    return [(x + offset_x, y + offset_y)
            for y, row in enumerate(shape)
            for x, ch in enumerate(row) if ch == "0"]


def new_grid():
    """The playfield: a dict from (x, y) to colour; empty = background."""
    return {}


def cell_color(grid, x, y):
    return grid.get((x, y), BACKGROUND)


def valid_position(grid, shape, offset_x, offset_y):
    """True if every filled cell is inside the board and on a free cell."""
    for x, y in cells_of(shape, offset_x, offset_y):
        if not (0 <= x < GRID_WIDTH and 0 <= y < GRID_HEIGHT):
            return False
        if cell_color(grid, x, y) != BACKGROUND:
            return False
    return True


def lock_piece(grid, shape, offset_x, offset_y, color):
    """Write a landed piece into the grid dict."""
    for x, y in cells_of(shape, offset_x, offset_y):
        grid[(x, y)] = color


def clear_rows(grid):
    """Delete full rows; shift the rows above down.

    A row is full when no cell in it has the background colour.
    Returns the number of rows deleted. The shift walks occupied
    cells sorted by y from the bottom up, so a cell is never moved
    onto a position that still has to be shifted.
    """
    full_rows = [y for y in range(GRID_HEIGHT)
                 if all(cell_color(grid, x, y) != BACKGROUND
                        for x in range(GRID_WIDTH))]
    if not full_rows:
        return 0
    deleted = len(full_rows)
    for y in full_rows:
        for x in range(GRID_WIDTH):
            grid.pop((x, y), None)
    # Shift everything above the lowest deleted row down by `deleted`.
    lowest = min(full_rows)
    for (x, y) in sorted(list(grid), key=lambda p: p[1], reverse=True):
        if y < lowest:
            grid[(x, y + deleted)] = grid.pop((x, y))
    return deleted


def fall_speed(score, base=0.27):
    """Book's difficulty rule: a higher score means a faster fall."""
    level = int(score * 0.01)
    return max(0.05, base - level * 0.02)


def render(grid, shape=None, ox=0, oy=0):
    """Text rendering of the board ('#' locked, '0' falling piece)."""
    rows = []
    for y in range(GRID_HEIGHT):
        row = ""
        for x in range(GRID_WIDTH):
            if shape and (x, y) in cells_of(shape, ox, oy):
                row += "0"
            elif cell_color(grid, x, y) != BACKGROUND:
                row += "#"
            else:
                row += "."
        rows.append(row)
    return "\n".join(rows)


def self_test():
    # 1. Four rotations return the original shape (all 7 pieces).
    for name, shape in SHAPES.items():
        r = shape
        for _ in range(4):
            r = rotate(r)
        assert r == shape, f"{name} did not return after 4 rotations"
    # 2. The I piece rotates from a vertical column to a horizontal row:
    #    after one rotation all four filled cells share one y.
    rotated_i = rotate(SHAPES["I"])
    ys = {y for _, y in cells_of(rotated_i)}
    assert len(ys) == 1, f"rotated I is not a horizontal row: {ys}"
    assert cells_of(rotated_i) != cells_of(SHAPES["I"])
    # 3. A piece cannot leave the board or overlap a locked cell. (The
    #    O piece's filled cells sit at local x=1,2, so offset -2 is the
    #    first offset that pushes a cell off the left edge.)
    grid = new_grid()
    assert not valid_position(grid, SHAPES["O"], -2, 0)
    assert not valid_position(grid, SHAPES["O"], 0, GRID_HEIGHT - 2)
    lock_piece(grid, SHAPES["O"], 4, 17, COLORS["O"])
    assert not valid_position(grid, SHAPES["O"], 4, 17)
    assert valid_position(grid, SHAPES["O"], 0, 0)
    # 4. Clearing one full row: row disappears, rows above drop by 1.
    grid = new_grid()
    for x in range(GRID_WIDTH):
        grid[(x, 19)] = COLORS["I"]
    grid[(0, 18)] = COLORS["T"]  # a cell above the full row
    assert clear_rows(grid) == 1
    assert (0, 19) in grid and (0, 18) not in grid, "cell above did not drop"
    assert all((x, 19) not in grid or grid[(x, 19)] == COLORS["T"]
               for x in range(GRID_WIDTH))
    # 5. Clearing two rows at once shifts by 2.
    grid = new_grid()
    for y in (18, 19):
        for x in range(GRID_WIDTH):
            grid[(x, y)] = COLORS["S"]
    grid[(5, 17)] = COLORS["Z"]
    assert clear_rows(grid) == 2
    assert (5, 19) in grid, "cell above two cleared rows did not drop by 2"
    # 6. A row with one gap is not cleared.
    grid = new_grid()
    for x in range(GRID_WIDTH - 1):
        grid[(x, 19)] = COLORS["L"]
    assert clear_rows(grid) == 0
    # 7. Difficulty: fall speed grows (interval shrinks) with score.
    assert fall_speed(0) > fall_speed(500) > fall_speed(2000)
    # 8. A short scripted drop: spawn, fall until blocked, lock, clear.
    grid = new_grid()
    score = 0
    shape, ox, oy = SHAPES["T"], 3, 0
    while valid_position(grid, shape, ox, oy + 1):
        oy += 1
    lock_piece(grid, shape, ox, oy, COLORS["T"])
    assert any(cell_color(grid, x, y) != BACKGROUND
               for x in range(GRID_WIDTH) for y in range(GRID_HEIGHT))
    print("tetris self-test: all 8 checks passed "
          "(4x rotation identity, rotation changes cells, bounds/overlap, "
          "single + double row clear with shift, gap row kept, "
          "score-based fall speed, scripted drop+lock)")
    print("Board after the scripted T drop:")
    print(render(grid))


if __name__ == "__main__":
    self_test()
