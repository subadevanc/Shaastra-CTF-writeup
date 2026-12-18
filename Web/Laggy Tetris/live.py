#!/usr/bin/env python3
# Laggy Tetris - live driver: start a session, crack its RNG from the leaked
# scores, solve 50 lines offline, wait out the 2s-per-window lag budget, submit.
#
# engine.py  = faithful Python port of the Rust `engine` crate (SRS + 7-bag +
#              line clears + end-of-window gravity/garbage). Self-test: it
#              regenerates the opening `deal`, which must match the server.
# solver.py  = El-Tetris placement AI packing pieces into 64-action windows.
import time, requests
from recover import recover
from engine import Game, deal_from
from solver import solve

BASE = "http://34.100.195.217:8081"


def post(path, body):
    return requests.post(BASE + path, json=body, timeout=15).json()


def main():
    resp = post("/api/start", {})
    s0, s1 = recover(resp["scores"])                 # Z3, ~2s
    assert deal_from(s0, s1) == resp["deal"], "RNG mismatch"   # verify the crack

    windows, lines = solve(Game(s0, s1))             # offline, must reach 50
    assert lines >= 50

    # /api/play rejects n windows until ~ n*2 - 0.5 s after the token was issued
    time.sleep(len(windows) * 2 - 0.5 + 0.3)

    out = post("/api/play", {"token": resp["token"], "windows": windows})
    print(out.get("status"), out.get("lines"))
    print(out.get("flag"))


if __name__ == "__main__":
    main()
