"""ai.py - the Minimax player, with alpha-beta pruning.

It only uses the five functions exported by game.py, so the AI never
touches the board directly: that is the clean game/AI interface.

A difficulty level is just three settings: depth, pruning on/off, and
how much randomness to add when picking among the good moves.
"""

import random

from game import (ROWS, COLS, EMPTY, legal_actions, result, terminal_test,
                  utility, winner)

# How much a line of 4 empty-ish cells is worth, by how many of our discs
# it already holds. A line with 3 of ours and 1 empty is nearly a win.
WINDOW_SCORE = {1: 1, 2: 10, 3: 50}

CENTER_BONUS = 6        # small reward for playing in the middle column

# A real win or loss must always beat any evaluation score, so we scale the
# +1 / -1 that game.utility() returns by a big number.
WIN_SCORE = 100000

INFINITY = 10 ** 9

# One dictionary defines every difficulty level. To add a level, add a line.
LEVELS = {
    "easy":   {"depth": 1, "pruning": False, "noise": 3, "name": "Easy"},
    "medium": {"depth": 4, "pruning": True,  "noise": 0, "name": "Medium"},
    "hard":   {"depth": 6, "pruning": True,  "noise": 0, "name": "Hard"},
}


def _all_windows():
    """Build once: every line of 4 cells (across, down, both diagonals)."""
    windows = []
    for row in range(ROWS):
        for col in range(COLS):
            if col + 3 < COLS:                      # horizontal
                windows.append([(row, col + i) for i in range(4)])
            if row + 3 < ROWS:                      # vertical
                windows.append([(row + i, col) for i in range(4)])
            if row + 3 < ROWS and col + 3 < COLS:   # diagonal down-right
                windows.append([(row + i, col + i) for i in range(4)])
            if row + 3 < ROWS and col - 3 >= 0:     # diagonal down-left
                windows.append([(row + i, col - i) for i in range(4)])
    return windows


WINDOWS = _all_windows()


def evaluate(state, player):
    """Score an unfinished position from `player`'s side.

    For every line of 4 cells that holds only one player's discs (plus
    empties), that player gets points: 1 for one disc, 10 for two, 50 for
    three. Our lines add to the score, the opponent's lines subtract.
    """
    board = state[0]
    opponent = 3 - player            # 1 <-> 2
    score = 0
    for window in WINDOWS:
        mine = 0
        theirs = 0
        for row, col in window:
            value = board[row][col]
            if value == player:
                mine += 1
            elif value == opponent:
                theirs += 1
        if mine and theirs:          # mixed line: nobody can win with it
            continue
        if mine:
            score += WINDOW_SCORE[mine]
        elif theirs:
            score -= WINDOW_SCORE[theirs]
    middle = COLS // 2
    for row in range(ROWS):
        if board[row][middle] == player:
            score += CENTER_BONUS
        elif board[row][middle] == opponent:
            score -= CENTER_BONUS
    return score


def _ordered(moves):
    """Put the middle columns first. Trying strong moves first makes
    alpha-beta prune much more, and costs nothing to compute."""
    return sorted(moves, key=lambda col: abs(col - COLS // 2))


def minimax(state, depth, alpha, beta, player, pruning=True):
    """Return the score of `state` for `player`, searching `depth` moves ahead.

    The player to move maximises the score, the opponent minimises it.
    When the depth runs out we call evaluate() instead of utility(),
    because the game is not finished yet.

    alpha is the best score the maximiser already has, beta the best the
    minimiser has. If alpha >= beta, the rest of this branch cannot change
    the result, so we stop looking at it (alpha-beta pruning).
    """
    if terminal_test(state):
        return WIN_SCORE * utility(state, player)
    if depth == 0:
        return evaluate(state, player)

    moves = _ordered(legal_actions(state))
    if state[1] == player:                      # our turn: maximise
        best = -INFINITY
        for move in moves:
            score = minimax(result(state, move), depth - 1, alpha, beta,
                            player, pruning)
            best = max(best, score)
            if pruning:
                alpha = max(alpha, best)
                if alpha >= beta:
                    break
        return best

    best = INFINITY                            # opponent's turn: minimise
    for move in moves:
        score = minimax(result(state, move), depth - 1, alpha, beta,
                        player, pruning)
        best = min(best, score)
        if pruning:
            beta = min(beta, best)
            if alpha >= beta:
                break
    return best


def score_moves(state, depth, pruning, player):
    """Return (score, move) for every legal move, best first.

    The root is written out by hand instead of calling minimax on the
    current state, because we need to know which move got which score.
    """
    scored = []
    alpha = -INFINITY
    for move in _ordered(legal_actions(state)):
        child = result(state, move)
        if terminal_test(child):
            score = WIN_SCORE * utility(child, player)
        else:
            score = minimax(child, depth - 1, alpha, INFINITY, player, pruning)
        scored.append((score, move))
        if pruning:
            alpha = max(alpha, score)
    scored.sort(key=lambda item: (item[0], -abs(item[1] - COLS // 2)),
                reverse=True)
    return scored


def choose_move(state, level):
    """Pick a move for the player to move, at the given difficulty level.

    easy   : shallow search, then a random pick among the moves that are
             close to the best one, so it is beatable and not robotic.
    medium : deeper search with pruning.
    hard   : full search depth with pruning and move ordering.
    """
    settings = LEVELS[level]
    player = state[1]
    scored = score_moves(state, settings["depth"], settings["pruning"], player)

    # If a move wins at once, always take it, whatever the level.
    for score, move in scored:
        child = result(state, move)
        if winner(child) == player:
            return move

    noise = settings["noise"]
    if noise > 0:
        best_score = scored[0][0]
        good = [move for score, move in scored if score >= best_score - noise]
        return random.choice(good)
    return scored[0][1]
