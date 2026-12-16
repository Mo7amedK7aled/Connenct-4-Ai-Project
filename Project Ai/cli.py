"""cli.py - the command line interface.

The only module that prints or reads input. It shows the board after
every move, rejects illegal moves with a clear message, and runs the
three modes: Human vs AI, AI vs AI, Human vs Human.

Run it with:  python3 cli.py
"""

import sys
import time

from ai import LEVELS, choose_move
from game import (COLS, EMPTY, PLAYER_ONE, PLAYER_TWO, initial_state,
                  legal_actions, result, terminal_test, winner)

SYMBOLS = {EMPTY: ".", PLAYER_ONE: "X", PLAYER_TWO: "O"}


def show_board(state):
    """Print the board, with the column numbers above it."""
    board = state[0]
    print()
    print("   " + " ".join(str(col + 1) for col in range(COLS)))
    for row in board:
        print("   " + " ".join(SYMBOLS[cell] for cell in row))
    print()


def ask_human_move(state, player):
    """Ask the human for a column; return it 0-based, or None to quit.

    It keeps asking until the answer is a column number that is not full,
    so an illegal move never reaches the rules.
    """
    free = legal_actions(state)
    while True:
        answer = input("Player %s (%s), choose a column 1-%d "
                       "(or q to quit): " % (player, SYMBOLS[player], COLS))
        answer = answer.strip().lower()
        if answer in ("q", "quit", "exit"):
            return None
        if not answer.isdigit():
            print("  That is not a number. Please type a column number from 1 to %d."
                  % COLS)
            continue
        col = int(answer) - 1
        if col < 0 or col >= COLS:
            print("  There is no column %s. Please type a number from 1 to %d."
                  % (answer, COLS))
            continue
        if col not in free:
            print("  Column %d is full. Please choose another one." % (col + 1))
            continue
        return col


def describe(player, players):
    """Name a player for the messages: 'you', or 'AI (Hard)'."""
    who = players[player]
    return "you" if who == "human" else "AI (%s)" % LEVELS[who]["name"]


def play_game(players):
    """Play one full game. `players` maps 1 and 2 to 'human' or a level name.

    Returns the winner (1, 2 or 0 for a draw), or None if the human quit.
    """
    state = initial_state()
    while not terminal_test(state):
        show_board(state)
        player = state[1]
        who = players[player]
        if who == "human":
            move = ask_human_move(state, player)
            if move is None:
                print("Game stopped.")
                return None
        else:
            start = time.time()
            move = choose_move(state, who)
            spent = time.time() - start
            print("  %s plays column %d   [%.2f s]"
                  % (describe(player, players), move + 1, spent))
        state = result(state, move)

    show_board(state)
    champ = winner(state)
    if champ == EMPTY:
        print("The board is full: it is a draw.")
    else:
        print("Player %s (%s) wins - %s!"
              % (champ, SYMBOLS[champ], describe(champ, players)))
    return champ


def ask_level(title):
    """Ask for a difficulty level and return its key."""
    print("\n%s" % title)
    keys = list(LEVELS)
    for number, key in enumerate(keys, start=1):
        name = LEVELS[key]["name"]
        print("  %d) %s  (depth %d)" % (number, name, LEVELS[key]["depth"]))
    while True:
        answer = input("Choose 1-%d [default 3]: " % len(keys)).strip()
        if answer == "":
            return keys[-1]
        if answer.isdigit() and 1 <= int(answer) <= len(keys):
            return keys[int(answer) - 1]
        print("  Please type a number from 1 to %d." % len(keys))


def main():
    """Show the menu and start the chosen mode."""
    print("=" * 46)
    print("   CONNECT FOUR  -  Minimax AI  -  Python")
    print("=" * 46)
    print("  1) Human vs AI")
    print("  2) AI vs AI")
    print("  3) Human vs Human")
    print("  q) Quit")
    choice = input("Choose a mode: ").strip().lower()

    if choice == "1":
        level = ask_level("AI difficulty:")
        first = input("Who starts? 1) You  2) AI  [default 1]: ").strip()
        players = {PLAYER_ONE: "human", PLAYER_TWO: level}
        if first == "2":
            players = {PLAYER_ONE: level, PLAYER_TWO: "human"}
        play_game(players)
    elif choice == "2":
        level_one = ask_level("Difficulty for X:")
        level_two = ask_level("Difficulty for O:")
        play_game({PLAYER_ONE: level_one, PLAYER_TWO: level_two})
    elif choice == "3":
        play_game({PLAYER_ONE: "human", PLAYER_TWO: "human"})
    else:
        print("Bye.")
        sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nBye.")
