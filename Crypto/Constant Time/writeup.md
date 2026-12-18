# Constant Time - crypto

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Flag:** `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}`

Files in the archive:

```text
ct aes.py        # a hand-rolled AES, ECB + PKCS#7
memo.txt         # public plaintext
memo.txt.enc     # its ciphertext (same key as the vault)
vault.txt.enc    # the secret, same key
```

So I get a known plaintext/ciphertext pair and a secret ciphertext, all under one
key. That smell (known-plaintext + reused key) plus the name "Constant Time" made
me go read the AES instead of attacking it as a black box.

## The planted flaw

The S-box has been replaced with just its affine step - the multiplicative
inverse in GF(2^8), the *only* nonlinear part of real AES, is gone:

```python
def sbox(x):
    return x ^ rotl8(x,1) ^ rotl8(x,2) ^ rotl8(x,3) ^ rotl8(x,4) ^ 0x63
```

Everything else in AES is already linear/affine over GF(2): ShiftRows is a
permutation, MixColumns is linear, AddRoundKey is XOR, and the key schedule uses
the same broken S-box. Drop the inverse and the entire cipher collapses to an
**affine** map:

```
E_K(P) = L(P) ^ M(K) ^ c
```

where `L` is a *fixed* 128x128 bit-matrix that doesn't depend on the key, and
`M(K) ^ c` is some constant for this key.

## Cancelling the key

Both files use the same key, so for the memo and the vault:

```
C_m = L(P_m) ^ M(K) ^ c
C_v = L(P_v) ^ M(K) ^ c
---------------------------------
C_v ^ C_m = L(P_v) ^ L(P_m) = L(P_v ^ P_m)
```

The key term vanishes. I know `P_m` and `C_m` (memo is public), so I just need
`L` and its inverse.

## Recovering L

`L` is linear, so I can read it off column by column by encrypting under an
all-zero key:

- `E_0(0)` is the affine constant.
- `E_0(e_i) ^ E_0(0)` is column `i`, for each unit vector `e_i`.

That's 129 calls to the block function. Then Gaussian-eliminate over GF(2) to
invert it (it came out invertible), and for each vault block:

```
P_v = L^-1( C_v ^ C_m ) ^ P_m
```

I wired this up in [`solve.py`](solve.py) - it loads `ct aes.py` directly (the
filename has a space), builds `L` from the zero-key encryptions, inverts it, and
decrypts every vault block. (If your copy names the raw block function something
other than `encrypt_block`, point the script at that.)

```bash
$ python3 solve.py
PRIVATE // prize vault release code
code: Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}
do not forward.
```

The last block unpadded cleanly (`\x02\x02`), so the recovery is right.

## Root cause

Removing the S-box inverse throws away AES's only nonlinearity, turning the cipher
into a key-dependent affine function. Reuse the key across a known and a secret
message and the key cancels under XOR. Use a real AES library and an
authenticated mode.
