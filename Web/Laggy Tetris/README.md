# Laggy Tetris - scripts

- `recover.py` - Z3 recovery of the xorshift128+ state from the 4 leaked scores (full, runnable).
- `live.py` - the live driver: start -> crack -> verify deal -> solve -> wait -> submit.
- `engine.py` *(not included)* - a line-for-line Python port of the Rust `engine`
  crate from `laggy-tetris-dist.tar.gz` (SRS rotation + kick tables, 7-bag
  generator, line clears, end-of-window gravity + garbage injection). Its
  self-test is "regenerate the opening deal", which must match the server.
- `solver.py` *(not included)* - an El-Tetris placement AI
  (`-0.510066*height + reward*lines - 0.6*holes - 0.284483*bumpiness`) that packs
  pieces into 64-action windows.

`engine.py` and `solver.py` are ports/standard code tied to the challenge's own
Rust source; `live.py` imports them. See `writeup.md` for the full narrative.
