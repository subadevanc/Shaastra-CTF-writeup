#!/usr/bin/env python3
# Bananino - keygen. 12 alnum chars; chain (3*k[i]+k[i+1])&255 == T[i] for i<11
# pins the whole key from k[0]; XOR of all 12 must be 9. Then the reward is
# out[j] = U[j] ^ key[j%12] ^ (7*j). Tables live in the binary at 0x2020 / 0x2040.
import string

d = open("bananino", "rb").read()
T = list(d[0x2020:0x2020 + 11])
U = list(d[0x2040:0x2040 + 32])

al = [ord(c) for c in string.ascii_letters + string.digits]
sols = []


def dfs(k):
    if len(k) == 12:
        x = 0
        for c in k:
            x ^= c
        if x == 9:
            sols.append(bytes(k))
        return
    i = len(k) - 1
    for c in al:
        if (3 * k[i] + c) & 255 == T[i]:
            dfs(k + [c])


for c in al:
    dfs([c])

for s in sols:
    out = bytes(((U[i] ^ s[i % 12]) ^ ((7 * i) & 255)) & 255 for i in range(32))
    print(s.decode(), out.decode())
