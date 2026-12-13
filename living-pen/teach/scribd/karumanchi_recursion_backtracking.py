"""Recursion + backtracking (Karumanchi Ch.2, sections 2.2-2.12).

Covers, in our own code:
  - recursive factorial (base case + recursive case)
  - Towers of Hanoi (book Problem-1): moves = 2^n - 1
  - recursive sorted-check (book Problem-2): O(n) time, O(n) stack
  - binary strings generation (book Problem-3): 2^n strings, T(n) = O(2^n)
  - k-ary strings (book Problem-4): k^n strings
  - N-Queens backtracking (book 2.11 example): n=4 -> 2, n=8 -> 92
  - largest region of 1s (book Problem-5): 8-direction flood fill
"""
import sys

sys.setrecursionlimit(10000)


# --- 2.4/2.5 recursion: base case + recursive case -------------------------
def factorial(n):
    if n <= 1:          # base case
        return 1
    return n * factorial(n - 1)   # recursive case: smaller subproblem


def is_sorted(a, i=0):
    """Book Problem-2: check sorted order recursively."""
    if i >= len(a) - 1:
        return True
    if a[i] > a[i + 1]:
        return False
    return is_sorted(a, i + 1)


# --- 2.9 Problem-1: Towers of Hanoi ----------------------------------------
def hanoi(n, src, dst, aux, moves):
    if n == 1:
        moves.append((src, dst))
        return
    hanoi(n - 1, src, aux, dst, moves)
    moves.append((src, dst))
    hanoi(n - 1, aux, dst, src, moves)


# --- 2.12 Problem-3/4: generate all binary / k-ary strings -----------------
def binary_strings(n):
    out = []

    def rec(k, cur):
        if k == 0:
            out.append("".join(cur))
            return
        for bit in "01":
            cur.append(bit)
            rec(k - 1, cur)
            cur.pop()          # backtrack: undo the choice

    rec(n, [])
    return out


def k_ary_strings(n, k):
    out = []

    def rec(depth, cur):
        if depth == 0:
            out.append(tuple(cur))
            return
        for v in range(k):
            cur.append(v)
            rec(depth - 1, cur)
            cur.pop()

    rec(n, [])
    return out


# --- 2.11: N-Queens by backtracking (prune attacked rows/cols/diagonals) ----
def n_queens(n):
    solutions = []
    cols, diag1, diag2 = set(), set(), set()
    board = []

    def place(row):
        if row == n:
            solutions.append(list(board))
            return
        for c in range(n):
            if c in cols or (row + c) in diag1 or (row - c) in diag2:
                continue            # prune: this square is attacked
            cols.add(c); diag1.add(row + c); diag2.add(row - c)
            board.append(c)
            place(row + 1)          # recurse to next row
            board.pop()             # backtrack: undo the choice
            cols.remove(c); diag1.remove(row + c); diag2.remove(row - c)

    place(0)
    return solutions


# --- 2.12 Problem-5: largest region of 1s (8-directional connectivity) -----
def largest_region(grid):
    rows, cols = len(grid), len(grid[0])
    seen = [[False] * cols for _ in range(rows)]

    def flood(r, c):
        if not (0 <= r < rows and 0 <= c < cols):
            return 0
        if seen[r][c] or grid[r][c] == 0:
            return 0
        seen[r][c] = True
        size = 1
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr or dc:
                    size += flood(r + dr, c + dc)
        return size

    return max((flood(r, c) for r in range(rows) for c in range(cols)), default=0)


if __name__ == "__main__":
    assert factorial(0) == 1 and factorial(5) == 120
    assert is_sorted([1, 2, 2, 5]) and not is_sorted([1, 3, 2])
    print("factorial(5) =", factorial(5), "| sorted-check OK")

    for n in (1, 2, 3, 4, 5):
        moves = []
        hanoi(n, "A", "C", "B", moves)
        assert len(moves) == 2 ** n - 1, (n, len(moves))
    print("Hanoi: n=4 ->", 2 ** 4 - 1, "moves = 2^n - 1  OK")

    assert len(binary_strings(3)) == 2 ** 3 == 8
    assert binary_strings(2) == ["00", "01", "10", "11"]
    assert len(k_ary_strings(3, 3)) == 3 ** 3 == 27
    print("binary strings n=3:", len(binary_strings(3)), "| k-ary n=3,k=3:", 27, " OK")

    assert len(n_queens(1)) == 1
    assert len(n_queens(4)) == 2
    assert len(n_queens(8)) == 92
    print("N-Queens: n=4 -> 2 solutions, n=8 -> 92 solutions  OK")

    grid = [
        [1, 1, 0, 0, 1],
        [0, 1, 0, 1, 1],
        [0, 0, 0, 0, 0],
        [1, 0, 1, 1, 0],
    ]
    assert largest_region(grid) == 3
    print("largest region of 1s =", largest_region(grid), " OK")
    print("ALL RECURSION/BACKTRACKING CHECKS PASSED")
