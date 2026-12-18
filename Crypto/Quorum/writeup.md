# crypto/Quorum - Shaastra (18 solves / 216 pts)

**Flag:** `Shaastra{never.zero.is.never.random.c58e}`

## The challenge

A 32-byte vault key is split with Shamir secret sharing (3 of 5) over GF(2^8). The shares are "dealt again every hour" so stolen shares go stale. We get:

- `quorum.py` - the dealer / combiner
- `shares_meera.csv`, `shares_kabir.csv` - every share each of them ever got (1080 hours each)
- `vault.enc` - AES-GCM blob, encrypted with the vault key

Meera and Kabir are two custodians, so in any single hour we only have **2 shares**. With a threshold of 3 that tells us nothing. The goal is to open the vault anyway.

## First look at the code

Most of `quorum.py` is textbook Shamir. For each key byte:

```python
coeffs = [byte] + [1 + secrets.randbelow(255) for _ in range(THRESHOLD - 1)]
```

So the polynomial is `f(x) = s + c1*x + c2*x^2`, where `s` is the key byte.

Two things jumped out at me:

1. The changelog says **"The vault key itself stays the same."** So `s` is identical in all 1080 hours. Only `c1` and `c2` are re-rolled.
2. `1 + randbelow(255)` gives a value in `1..255`. The coefficients are **never zero**. This is the "fix from the audit" in v1.2 (they probably worried about a zero coefficient dropping the degree and letting fewer shares open the deal).

That "fix" is the bug. In real Shamir the coefficients are uniform over the whole field, including 0. Here they are uniform over the field minus 0, and that leaks information.

## The idea

Take one byte position and one hour. Meera has `(a, ya)` and Kabir has `(b, yb)`:

```
ya = s + c1*a + c2*a^2
yb = s + c1*b + c2*b^2
```

That is 2 equations in 3 unknowns, so alone it gives nothing. But if I **guess** `s`, the system becomes 2 equations in 2 unknowns. It is linear over GF(2^8) and the determinant `a*b^2 + a^2*b` is non-zero because `a != b`, so I can solve for `c1` and `c2` uniquely.

Now the guess is only valid if **both `c1` and `c2` come out non-zero**. If a guess forces `c1 = 0` or `c2 = 0`, it can't be the real secret, so I throw it out.

Each hour kills a couple of wrong candidates out of 256. The real `s` never gets killed, because the real coefficients really were non-zero. After 1080 hours, every wrong candidate has been hit, and exactly one is left per byte.

Because the key is the same in every hour, the info from all the hours stacks up. The hourly re-dealing was meant to help security, but it gives us more samples to work with.

## Solving

For each byte `i` (0..31):

1. Start with all 256 candidates.
2. For each hour, for each remaining candidate `s`:
   - `u = ya ^ s`, `v = yb ^ s`
   - solve `u = c1*a + c2*a^2`, `v = c1*b + c2*b^2` by Cramer's rule
   - drop `s` if `c1 == 0` or `c2 == 0`
3. One candidate should be left.

Result: all 32 bytes ended up with exactly 1 candidate.

```
key = 26974403911edd1dd5a2bbbe529716838a31412a8ecc058df622e15d4d327a23
```

Feeding that to `unseal()` decrypts the vault:

```
PRIZE VAULT // release code
code: Shaastra{never.zero.is.never.random.c58e}
Change the code after the ceremony.
```

## Solve script

Needs `pip install pycryptodome`. Put it next to `quorum.py` and the CSVs.

```python
import csv
import quorum
from quorum import gmul, unseal

# lookup tables, the plain python gmul/ginv are too slow for this many loops
INV = [0] + [quorum.ginv(a) for a in range(1, 256)]
MUL = [[gmul(a, b) for b in range(256)] for a in range(256)]


def load(path):
    rows = list(csv.reader(open(path)))[1:]          # skip header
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
            if c1 == 0 or c2 == 0:          # impossible, dealer never uses 0
                cand[i].discard(s)

print([len(c) for c in cand])                # should be all 1s
key = bytes(min(c) for c in cand)
print(key.hex())
print(unseal(open("vault.enc", "rb").read(), key).decode())
```

## Takeaways

- Excluding zero from Shamir coefficients is a real leak. It looks harmless, but over many dealings of the same secret it narrows the secret down to one value.
- Re-dealing the shares while keeping the same secret doesn't give forward security. Every old deal still constrains the secret, and an attacker who kept the old shares can combine them all.
- To refresh properly, use uniform coefficients over the whole field (zero included), or better, do proportional share refresh and rotate the secret itself.
