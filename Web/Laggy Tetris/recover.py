#!/usr/bin/env python3
# Laggy Tetris - recover xorshift128+ state from the 4 leaked "high scores".
# scores[i] = (next() >> 12), i.e. the top 52 bits of four consecutive outputs.
# 208 known bits >> 128 bits of state, so Z3 nails it.
import z3


def step(a, b):
    # one next(): state (s0,s1)=(a,b) -> (b, ns1); output = ns1 + b (64-bit add)
    t = a ^ (a << 23)
    ns1 = t ^ b ^ z3.LShR(t, 18) ^ z3.LShR(b, 5)
    return b, ns1, ns1 + b


def recover(scores):
    s0, s1 = z3.BitVec("s0", 64), z3.BitVec("s1", 64)
    sol, a, b = z3.Solver(), s0, s1
    for i in range(4):
        a, b, out = step(a, b)
        sol.add(z3.LShR(out, 12) == scores[i])     # top 52 bits are leaked
    assert sol.check() == z3.sat
    m = sol.model()
    return m[s0].as_long(), m[s1].as_long()


if __name__ == "__main__":
    import sys, json
    print(recover(json.loads(sys.argv[1])))        # pass the scores array as JSON
