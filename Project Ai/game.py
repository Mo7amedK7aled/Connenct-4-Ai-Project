"""game.py - Connect Four rules and game state.

The state and the rules only: no printing, nothing about the AI. Keeping
them separate means the AI can be tested without a screen.

The AI talks to the game through five functions:
    initial_state(), legal_actions(state), result(state, action),
    terminal_test(state) and utility(state, player).
"""

ROWS = 6
COLS = 7
EMPTY = 0
PLAYER_ONE = 1          # prints as X, always moves first
PLAYER_TWO = 2          # prints as O

# A state is a tuple of three things:
#   board     : tuple of ROWS rows, each row a tuple of COLS cells (0, 1 or 2)
#   player    : 1 or 2, the player whose turn it is now
#   last_move : (row, col) of the last disc played, or None at the start
# We keep last_move so the winner check only looks at lines through that disc.


def initial_state():
    """Return the empty starting state. X (player 1) moves first."""
    board = tuple(tuple(EMPTY for _ in range(COLS)) for _ in range(ROWS))
    return (board, PLAYER_ONE, None)


def other(player):
    """Return the opponent of a player."""
    return PLAYER_TWO if player == PLAYER_ONE else PLAYER_ONE


def legal_actions(state):
    """Return the columns that are not full, as a list of 0-based indexes."""
    board = state[0]
    return [col for col in range(COLS) if board[0][col] == EMPTY]


def result(state, action):
    """Play `action` (a column index) and return the new state.

    The disc falls to the lowest empty row of that column. The board is
    rebuilt as new tuples instead of being changed, so the old state stays
    valid and the AI can explore many moves without copying mistakes.
    """
    board, player, _ = state
    col = action
    row = ROWS - 1
    while board[row][col] != EMPTY:
        row -= 1
    new_rows = list(board)
    new_row = list(new_rows[row])
    new_row[col] = player
    new_rows[row] = tuple(new_row)
    return (tuple(new_rows), other(player), (row, col))


def _four_in_line(board, row, col, step_row, step_col, player):
    """True if 4 discs of `player` in a row pass through (row, col)."""
    count = 0
    for step in range(-3, 4):
        r = row + step * step_row
        c = col + step * step_col
        if 0 <= r < ROWS and 0 <= c < COLS and board[r][c] == player:
            count += 1
            if count == 4:
                return True
        else:
            count = 0
    return False


def winner(state):
    """Return the player who has four in a line, or EMPTY if nobody has."""
    board, _, last_move = state
    if last_move is None:
        return EMPTY
    row, col = last_move
    player = board[row][col]
    # Four directions: horizontal, vertical, and the two diagonals.
    for step_row, step_col in ((0, 1), (1, 0), (1, 1), (1, -1)):
        if _four_in_line(board, row, col, step_row, step_col, player):
            return player
    return EMPTY


def terminal_test(state):
    """True when somebody won or the board is full (a draw)."""
    return winner(state) != EMPTY or not legal_actions(state)


def utility(state, player):
    """Score of a finished state seen from `player`'s side."""
    win = winner(state)
    if win == EMPTY:
        return 0                    # draw
    return 1 if win == player else -1
