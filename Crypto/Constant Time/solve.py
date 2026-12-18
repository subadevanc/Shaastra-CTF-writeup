#!/usr/bin/env python3
# Constant Time - the custom AES drops the S-box inverse and keeps only the affine
# part, so the whole cipher is affine over GF(2): E_K(P) = L(P) ^ M(K) ^ c, with L
# fixed (key-independent). XOR a known memo block against a vault block to cancel
# the key, recover L from unit-vector encryptions under a zero key, invert it.
#
# Run next to the challenge files:  ct aes.py, memo.txt, memo.txt.enc, vault.txt.enc
import importlib.util

# the challenge module name has a space in it; load it by path.
spec = importlib.util.spec_from_file_location("ctaes", "ct aes.py")
ctaes = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ctaes)

enc = ctaes.encrypt_block          # single 16-byte block, raw ECB round function
ZERO = bytes(16)


def xor(a, b):
    return bytes(x ^ y for x, y in zip(a, b))


def blocks(b):
    return [b[i:i + 16] for i in range(0, len(b), 16)]


# --- build the 128x128 bit matrix L over GF(2) using an all-zero key ---------
K0 = bytes(16)
base = enc(ZERO, K0)                       # E_0(0) = affine constant
cols = []
for bit in range(128):
    e = bytearray(16)
    e[bit // 8] |= 1 << (7 - (bit % 8))
    cols.append(int.from_bytes(xor(enc(bytes(e), K0), base), "big"))  # L(e_i)


def apply_L(x_int):
    out = 0
    for bit in range(128):
        if (x_int >> (127 - bit)) & 1:
            out ^= cols[bit]
    return out


def invert_L():
    # Gaussian elimination over GF(2): track A|I, return inverse as 128 row-ints.
    A = cols[:]                                   # columns as integers
    # convert to rows
    rows = []
    for r in range(128):
        v = 0
        for c in range(128):
            v = (v << 1) | ((A[c] >> (127 - r)) & 1)
        rows.append((v << 128) | (1 << (127 - r)))
    for col in range(128):
        piv = next(r for r in range(col, 128) if (rows[r] >> (255 - col)) & 1)
        rows[col], rows[piv] = rows[piv], rows[col]
        for r in range(128):
            if r != col and (rows[r] >> (255 - col)) & 1:
                rows[r] ^= rows[col]
    return [row & ((1 << 128) - 1) for row in rows]


INV = invert_L()


def apply_inv(x_int):
    out = 0
    for r in range(128):
        if bin(INV[r] & x_int).count("1") & 1:
            out |= 1 << (127 - r)
    return out


# --- recover the vault -------------------------------------------------------
Pm = blocks(open("memo.txt", "rb").read())
Cm = blocks(open("memo.txt.enc", "rb").read())
Cv = blocks(open("vault.txt.enc", "rb").read())

Pm0 = int.from_bytes(Pm[0], "big")
Cm0 = int.from_bytes(Cm[0], "big")

pt = b""
for c in Cv:
    d = int.from_bytes(c, "big") ^ Cm0            # L(Pv) ^ L(Pm0) = L(Pv ^ Pm0)
    x = apply_inv(d) ^ Pm0                        # Pv
    pt += x.to_bytes(16, "big")

pad = pt[-1]
print(pt[:-pad].decode(errors="replace"))
