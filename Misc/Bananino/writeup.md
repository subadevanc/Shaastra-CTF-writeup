# Bananino (Shaastra CTF, misc/rev, 197 pts)

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Flag:** `Shaastra{k3y_g3n_m4k3s_m3_d1zzy}`
**Key:** `R3V3RS3M4NGO`

The challenge gives one ELF, `bananino`, that asks for a license key. The hint says brute-forcing the whole key space won't work, so the plan is to read the checker and solve it.

## 1. First look

```
$ file bananino
ELF 64-bit LSB pie executable, x86-64, dynamically linked, stripped
$ strings -n 4 bananino
...
Enter license key:
Invalid key.
License accepted. Your reward:
```

It's stripped, but the imports are small: `fgets`, `strlen`, `strcspn`, `printf`, `putchar`, `puts`. So it reads a line, checks it, and prints the "reward" one char at a time with `putchar`. The flag is not stored as plain text, so it must be decoded at runtime using the key.

I didn't run it in a debugger. The code is tiny, so I just read the disassembly:

```
$ objdump -d -M intel --no-show-raw-insn bananino
```

`main` is at `0x123c`, and there's a small helper at `0x1209`.

## 2. Reading the code

**Helper at 0x1209** is `isalnum`: it returns 1 for `A-Z` (0x41-0x5a) and `0-9` (0x30-0x39), otherwise 0. The `0x40 < c <= 0x5a` and `0x2f < c <= 0x39` compares give it away. There is no lowercase check, so the key is uppercase letters and digits.

**main** does these checks in order:

1. `fgets(buf, 0x40)`, then `strcspn(buf, "\n")` strips the newline.
2. `strlen(buf) == 0xc`, so the key is **12 characters**.
3. Every one of the 12 chars must pass the alnum helper.
4. For `i` in `0..10` (the loop runs while `i <= 0xa`):
   `(3*k[i] + k[i+1]) & 0xff == T[i]`, where `T` is 11 bytes at file offset `0x2020`. The `lea edx,[eax+eax]` / `add edx,eax` pattern is the `*3`.
5. XOR of all 12 bytes must equal `0x09`.
6. If everything passes, it prints 32 bytes. For `j` in `0..31` it outputs
   `(U[j] ^ k[j % 12] ^ (7*j)) & 0xff`, where `U` is 32 bytes at `0x2040`.
   The `imul 0x2aaaaaab` / `shr 0x20` block is just the compiler computing `j % 12` without a `div`. `ecx<<3 - ecx` is `7*j`.

## 3. Why you don't need to brute force

Check 4 chains the characters together:

```
k[i+1] = (T[i] - 3*k[i]) mod 256
```

So if I guess `k[0]`, the other 11 chars are fixed. `k[0]` can only be one of 62 alphanumerics (really 36, since it must be uppercase or digit). I try each one, build the chain, drop it if any char fails the alnum check, then test the XOR condition. That's a few dozen candidates at most.

## 4. Solver



Pull the two tables straight out of the binary and search (full script: [`solve.py`](solve.py)):

```python
import string
d = open('bananino','rb').read()
T = list(d[0x2020:0x2020+11])
U = list(d[0x2040:0x2040+32])

al = [ord(c) for c in string.ascii_letters + string.digits]
sols = []

def dfs(k):
    if len(k) == 12:
        x = 0
        for c in k: x ^= c
        if x == 9: sols.append(bytes(k))
        return
    i = len(k) - 1
    for c in al:
        if (3*k[i] + c) & 255 == T[i]:
            dfs(k + [c])

for c in al: dfs([c])

for s in sols:
    out = bytes(((U[i] ^ s[i % 12]) ^ ((7*i) & 255)) & 255 for i in range(32))
    print(s, out)
```

Output:

```
1
b'R3V3RS3M4NGO' b'Shaastra{k3y_g3n_m4k3s_m3_d1zzy}'
```

Exactly one key survives all the checks. (I allowed lowercase in my search alphabet; it still found only the uppercase one, so the XOR constraint is what pins it down.)

## 5. Confirm on the real binary

```
$ echo R3V3RS3M4NGO | ./bananino
Enter license key: License accepted. Your reward: Shaastra{k3y_g3n_m4k3s_m3_d1zzy}
```

## Takeaways

- The "reward" bytes are decrypted with the key itself, so you can't just `strings` the flag. You need the right key.
- A linear chain like `3*a + b == const` leaks the whole key from one guess. The key space looks like 36^12, but it collapses to a handful of candidates.
- Static analysis was enough here. No debugger, no angr, only `objdump` and about 20 lines of Python.
