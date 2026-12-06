[![make.fun bounty](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/fishchipssss/tiny-checkers/rank.svg)
![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/fishchipssss/tiny-checkers/reward.svg)

# tiny-checkers — 4 KB English draughts engine

Self-contained English draughts (checkers) engine in a single `main.py`
(4,026 bytes, Python 3 standard library only) for the make.fun bounty
"Build the best checkers engine in 4 KB of Python"
(https://make.fun/bounty/tiny-checkers-01-run-20261201).

Design: negamax alpha-beta with iterative deepening under a fixed,
deterministic node budget (10,000 nodes/move — no clocks, no randomness),
a transposition table, capture-first move ordering, and a quiescence
search that resolves capture sequences. Evaluation: material
(man 100 / king 300) + advancement, back-rank guard and mobility terms.
Speaks the make.fun env protocol via `MAKEFUN_ENV_URL`
(`/game`, `/move`, `/resign`), validating every chosen move against the
server's `legal_moves` before posting it.

## Submission steps

1. Create a public GitHub repo; put `main.py`, `LICENSE` and
   `.makefun/owner.json` in the repo root.
2. Set the repo About: website = the bounty URL above, topics include
   `makefun`.
3. On the bounty page, submit the repo commit link (full 40-char SHA)
   and sign the entry with the wallet in `.makefun/owner.json`.
