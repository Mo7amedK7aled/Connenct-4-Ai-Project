# Connect Four with a Minimax AI

A small command line Connect Four game in plain Python 3 (standard library
only). A Minimax player with alpha-beta pruning, three difficulty levels and
three game modes.

## Files

| File | What it does |
| --- | --- |
| `game.py` | The game state and the rules. No printing, no AI. |
| `ai.py` | The Minimax player with alpha-beta pruning and the difficulty levels. |
| `cli.py` | The command line interface: board, input, modes. |

`game.py` exposes five functions that the AI uses and nothing else:
`initial_state()`, `legal_actions(state)`, `result(state, action)`,
`terminal_test(state)`, `utility(state, player)`. That is the interface
between the game and the AI.

## How to run

You need Python 3.8 or newer. No packages to install.

```
cd connect4
python3 cli.py
```

Then pick a mode from the menu:

1. **Human vs AI**: you choose the difficulty and who starts.
2. **AI vs AI**: you choose a difficulty for X and one for O.
3. **Human vs Human**: two players on the same keyboard.

Moves are column numbers from `1` to `7`. Type `q` to stop a game.

The board is printed after every move. Column numbers are above the board,
`X` is player 1 (always first) and `O` is player 2.

```
   1 2 3 4 5 6 7
   . . . . . . .
   . . . . . . .
   . . . O . . .
   . . . X . . .
   . . O O O . .
   . X X O X X X
```

Illegal input is rejected and you are asked again:

- something that is not a number: `That is not a number. Please type a column number from 1 to 7.`
- a number outside the board: `There is no column 9. Please type a number from 1 to 7.`
- a full column: `Column 4 is full. Please choose another one.`

## Difficulty levels

| Level | Search depth | Pruning | Randomness | Typical move time |
| --- | --- | --- | --- | --- |
| Easy | 1 ply | no | picks randomly among moves close to the best | under 0.01 s |
| Medium | 4 plies | yes | none, always the best move found | about 0.01 s |
| Hard | 6 plies | yes | none, best move with ordered moves | about 0.05 s, worst seen 0.33 s |

Every level answers at once on a normal laptop. A win or a loss is scored
`100000` and `-100000`, so a real win always beats any heuristic score.
With a shallow search the AI still grabs a win and still blocks a line of
three, but it cannot see far enough ahead, which is what makes it easy.

Levels are defined in one dictionary in `ai.py`:

```python
LEVELS = {
    "easy":   {"depth": 1, "pruning": False, "noise": 3, "name": "Easy"},
    "medium": {"depth": 4, "pruning": True,  "noise": 0, "name": "Medium"},
    "hard":   {"depth": 6, "pruning": True,  "noise": 0, "name": "Hard"},
}
```

## Measured results

Self-play on one machine, 9 games (every pair of levels, X and O):

| Game | Moves | Winner |
| --- | --- | --- |
| easy vs medium | 18 | medium |
| easy vs hard | 18 | hard |
| medium vs easy | 13 | medium |
| medium vs hard | 32 | hard |
| hard vs easy | 9 | hard |
| hard vs medium | 39 | hard |
| hard vs hard | 13 | X |

Hard answered in 0.05 s on average and 0.33 s at worst in those games.
Alpha-beta pruning cut the search a lot: from the empty board at depth 5 the
AI visits 19,607 nodes without pruning and 722 with it.

## A note on the rules

The board is 6 rows by 7 columns. A disc falls to the lowest empty cell of
its column. Four discs in a line (across, down or on either diagonal) win.
If the board fills up with no line of four, the game is a draw.

## Architecture

```mermaid
flowchart TD
subgraph group_interaction["Command-line play"]
  node_cli["CLI and game loop<br/>[cli.py]"]
end
subgraph group_engine["Game and AI"]
  node_rules["Rules and state<br/>[game.py]"]
  node_ai["Minimax player<br/>[ai.py]"]
end
node_player(("Human player"))
node_player -->|"chooses mode and moves"| node_cli
node_cli -->|"creates and updates state"| node_rules
node_cli -->|"requests AI move"| node_ai
node_ai -->|"searches game states"| node_rules
node_cli -->|"displays board and result"| node_player
click node_cli "https://github.com/mo7amedk7aled/connenct-4-ai-project/blob/main/Project%20Ai/cli.py"
click node_rules "https://github.com/mo7amedk7aled/connenct-4-ai-project/blob/main/Project%20Ai/game.py"
click node_ai "https://github.com/mo7amedk7aled/connenct-4-ai-project/blob/main/Project%20Ai/ai.py"
classDef toneNeutral fill:#f8fafc,stroke:#334155,stroke-width:1.5px,color:#0f172a
classDef toneBlue fill:#dbeafe,stroke:#2563eb,stroke-width:1.5px,color:#172554
classDef toneAmber fill:#fef3c7,stroke:#d97706,stroke-width:1.5px,color:#78350f
classDef toneMint fill:#dcfce7,stroke:#16a34a,stroke-width:1.5px,color:#14532d
classDef toneRose fill:#ffe4e6,stroke:#e11d48,stroke-width:1.5px,color:#881337
classDef toneIndigo fill:#e0e7ff,stroke:#4f46e5,stroke-width:1.5px,color:#312e81
classDef toneTeal fill:#ccfbf1,stroke:#0f766e,stroke-width:1.5px,color:#134e4a
class node_cli toneBlue
class node_rules,node_ai toneAmber
class node_player toneIndigo
```
