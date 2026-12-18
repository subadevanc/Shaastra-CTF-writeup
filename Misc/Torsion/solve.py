#!/usr/bin/env python3
# Torsion - invert the self-modifying Befunge checker. 128 steps, 4 passes over
# 32 chars. S2 is input-independent (harvest from any run). 251 is prime so each
# step is reversible; undo last-to-first.
#
# bftrace is a copy of befunge.py with g/p logging added (see writeup).
import bftrace as t

src = open("torsion.bf").read().split("\n")
row = lambda y: [ord(c) for c in src[y]]
r2, r3 = row(2), row(3)
target = [(r2[i + 1] - 65) * 16 + (r3[i + 1] - 65) for i in range(32)]

# S2 depends only on position + fixed code cells, so grab it from a dummy run
log = []
t.run("a" * 32, log)
S2 = [l[3] for l in log if l[0] == "p" and l[1] == 2 and l[2] == 4][1:]   # skip initial 137

R = target[:]
K = 63001
for j in range(127, -1, -1):
    i = j % 32
    P = R[(i - 1) % 32]
    N = R[(i + 1) % 32]
    out = R[i]
    if j == 0:
        k, op = 3, 1
    else:
        k = P % 9 + 1
        op = 1 if P % 2 == 0 else -1
    rhs = (out - op * P * N - S2[j] - K) % 251
    R[i] = rhs * pow(k, -1, 251) % 251

print(bytes(R).decode())
