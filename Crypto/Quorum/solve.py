#!/usr/bin/env python3
# Quorum - Shamir over GF(2^8) with coefficients drawn from 1..255 (never 0).
# Same secret every hour, only 2 shares/hour. Guess each secret byte: it forces
# c1,c2 uniquely; drop the guess if either is 0 (dealer never uses 0). 1080 hours
# of constraints leave exactly one candidate per byte.
# Needs: pip install pycryptodome ; run next to quorum.py and the CSVs.
import csv
import quorum
from quorum import gmul, unseal

INV = [0] + [quorum.ginv(a) for a in range(1, 256)]
MUL = [[gmul(a, b) for b in range(256)] for a in range(256)]


def load(path):
    rows = list(csv.reader(open(path)))[1:]            # skip header
    return {int(h): (int(x), bytes.fromhex(s)) for h, x, s in rows}


M = load("shares_meera.csv")
K = load("shares_kabir.csv")

cand = [set(range(256)) for _ in range(32)]

for hour in M:
    a, sa = M[hour]
    b, sb = K[hour]
    a2, b2 = MUL[a][a], MUL[b][b]
    det_inv = INV[MUL[a][b2] ^ MUL[a2][b]]
    for i in range(32):
        for s in list(cand[i]):
            u = sa[i] ^ s
            v = sb[i] ^ s
            c1 = MUL[det_inv][MUL[u][b2] ^ MUL[a2][v]]
            c2 = MUL[det_inv][MUL[a][v] ^ MUL[b][u]]
            if c1 == 0 or c2 == 0:                     # impossible for the real s
                cand[i].discard(s)

print([len(c) for c in cand])                          # expect all 1s
key = bytes(min(c) for c in cand)
print(key.hex())
print(unseal(open("vault.enc", "rb").read(), key).decode())
