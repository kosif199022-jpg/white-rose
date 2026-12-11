"""Tic-tac-toe with a computer opponent — the algorithm from
Learning Python by Building Games (Sachin Kafle, Packt 2019), Ch. 2-4,
re-implemented in our own words in modern Python.

Book's design, distilled:
  * Board = a list of 10 cells; index 0 is unused, positions 1-9 map to
    the numpad layout (7 8 9 / 4 5 6 / 1 2 3).
  * Win = any full row, column or diagonal of one player's mark.
  * Computer move priority (makeComputerMove):
      1. win on this move if possible,
      2. block the human's winning move,
      3. take the centre (5),
      4. take a random free corner,
      5. take a random free side.
  * The computer "thinks" by trying each move on a *copy* of the board
    (boardCopy) so the real board is never disturbed.
  * A single boolean toggles the turn; try/except guards bad input.

Run: python3 learning_python_games_tictactoe.py
  --play   play a game against the computer in the terminal.
Without flags it runs the self-tests and prints a demo game.
"""

import random
import sys

WIN_LINES = (
    (7, 8, 9), (4, 5, 6), (1, 2, 3),   # rows
    (7, 4, 1), (8, 5, 2), (9, 6, 3),   # columns
    (7, 5, 3), (9, 5, 1),               # diagonals
)


def new_board():
    """A fresh board: index 0 unused, cells 1-9 empty."""
    return [" "] * 10


def print_board(board):
    print(" " + board[7] + " | " + board[8] + " | " + board[9])
    print("-----------")
    print(" " + board[4] + " | " + board[5] + " | " + board[6])
    print("-----------")
    print(" " + board[1] + " | " + board[2] + " | " + board[3])


def is_winner(board, player):
    """True if `player` occupies any full row, column or diagonal."""
    return any(all(board[i] == player for i in line) for line in WIN_LINES)


def is_space_available(board, move):
    return board[move] == " "


def make_move(board, player, move):
    board[move] = player


def board_copy(board):
    """A clone to experiment on without touching the real board."""
    return [cell for cell in board]


def free_moves(board, moves):
    return [m for m in moves if is_space_available(board, m)]


def random_move(board, moves):
    available = free_moves(board, moves)
    return random.choice(available) if available else None


def computer_move(board, computer):
    """The book's priority ladder: win > block > centre > corner > side."""
    human = "O" if computer == "X" else "X"

    # 1. Win on this move, if possible.
    for pos in range(1, 10):
        clone = board_copy(board)
        if is_space_available(clone, pos):
            make_move(clone, computer, pos)
            if is_winner(clone, computer):
                return pos
    # 2. Block the human's winning move.
    for pos in range(1, 10):
        clone = board_copy(board)
        if is_space_available(clone, pos):
            make_move(clone, human, pos)
            if is_winner(clone, human):
                return pos
    # 3. Take the centre.
    if is_space_available(board, 5):
        return 5
    # 4. Take a random corner.
    move = random_move(board, [1, 3, 7, 9])
    if move is not None:
        return move
    # 5. Take a random side.
    return random_move(board, [2, 4, 6, 8])


def play_game(human_moves, human="X", computer="O", verbose=False):
    """Play a scripted game: human moves come from `human_moves` (a list
    of positions); the computer answers with computer_move(). Returns
    ('X'|'O'|'draw', final board)."""
    board = new_board()
    is_human_turn = True
    it = iter(human_moves)
    while True:
        if is_human_turn:
            try:
                move = next(it)
            except StopIteration:
                return "draw", board
            if not (1 <= move <= 9) or not is_space_available(board, move):
                continue  # illegal scripted move: skip, human retries
            make_move(board, human, move)
            if verbose:
                print_board(board)
            if is_winner(board, human):
                return human, board
        else:
            move = computer_move(board, computer)
            if move is None:
                return "draw", board
            make_move(board, computer, move)
            if verbose:
                print_board(board)
            if is_winner(board, computer):
                return computer, board
        if all(cell != " " for cell in board[1:]):
            return "draw", board
        is_human_turn = not is_human_turn


def interactive():
    board = new_board()
    human, computer = "X", "O"
    is_human_turn = True
    print("Tic-tac-toe. You are X. Enter a position 1-9 (numpad layout).")
    while True:
        print_board(board)
        if is_human_turn:
            try:
                move = int(input("Your move (1-9): ").strip())
            except ValueError:
                print("Please enter only a number from 1 to 9.")
                continue
            if not (1 <= move <= 9) or not is_space_available(board, move):
                print("That square is taken or out of range. Try again.")
                continue
            make_move(board, human, move)
            if is_winner(board, human):
                print_board(board)
                print("You win!")
                return
        else:
            move = computer_move(board, computer)
            make_move(board, computer, move)
            print(f"Computer plays {move}.")
            if is_winner(board, computer):
                print_board(board)
                print("Computer wins!")
                return
        if all(cell != " " for cell in board[1:]):
            print_board(board)
            print("Draw!")
            return
        is_human_turn = not is_human_turn


def self_test():
    # 1. Win detection on every line.
    for line in WIN_LINES:
        b = new_board()
        for i in line:
            b[i] = "X"
        assert is_winner(b, "X"), f"missed win on {line}"
        assert not is_winner(b, "O")
    # 2. Computer takes an immediate win (X at 7,8 -> plays 9).
    b = new_board()
    b[7] = b[8] = "O"
    assert computer_move(b, "O") == 9, "computer missed a winning move"
    # 3. Computer blocks the human's win (X at 1,2 -> plays 3).
    b = new_board()
    b[1] = b[2] = "X"
    assert computer_move(b, "O") == 3, "computer failed to block"
    # 4. Computer takes the centre on an empty board.
    assert computer_move(new_board(), "O") == 5
    # 5. board_copy is a real copy: experimenting never mutates the board.
    b = new_board()
    clone = board_copy(b)
    clone[5] = "X"
    assert b[5] == " "
    # 6. The book's heuristic is good but NOT unbeatable: a fork (two
    #    threats at once) beats win/block/centre/corner/side, because
    #    blocking one threat leaves the other. With a fixed seed the
    #    count is deterministic; we assert it stays rare, and print it.
    random.seed(0)
    losses = 0
    for _ in range(300):
        moves = list(range(1, 10))
        random.shuffle(moves)
        result, _ = play_game(moves, human="X", computer="O")
        if result == "X":
            losses += 1
    assert losses <= 5, f"computer lost {losses}/300 games to random play"
    print("tic-tac-toe self-test: all 6 checks passed "
          "(win lines, take-win, block, centre, board copy, "
          f"computer lost only {losses}/300 games to random play — "
          "the heuristic is strong but beatable by forks)")
    # Demo game.
    random.seed(7)
    result, final = play_game([1, 9, 2, 8, 3], verbose=False)
    print("Demo game (human plays 1,9,2,8,3):", result)
    print_board(final)


if __name__ == "__main__":
    if "--play" in sys.argv:
        interactive()
    else:
        self_test()
