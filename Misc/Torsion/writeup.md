# Torsion (Shaastra CTF, misc) - writeup

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Flag:** `Shaastra{s3lf_r3wr1t1ng_0pc0d3s}`

Challenge: a flag checker written in Befunge-93 on an 80x25 torus. You get the program and a small reference interpreter. The hint says patching is up to you, but it "might not like that".

## First look

The zip has three files: `README.md`, `befunge.py` and `torsion.bf`. I ran the checker with a junk guess to see what it does:

```
$ echo -n 'Shaastra{test}' | python3 befunge.py torsion.bf
Nope
```

Reading the Befunge by eye is painful, so I printed the grid with row numbers. Rows 2 and 3 look like data, 32 letters each, all between `A` and `P`. That is 16 letters, so each one is a nibble. Two letters make one byte, so there are 32 expected bytes. The flag is also 32 characters, which fits.

## Tracing it

I did not want to trace 50k steps by hand, so I copied the interpreter and added a log. Every `g` (read cell) and `p` (write cell) prints its coordinates and value. Running it on a dummy input gave me the shape of the program:

1. **Input loop.** It reads 32 characters into row 1 (x = 1..32). Row 4 is used for variables: a counter, a running state, and a few temporaries.
2. **Main loop.** It runs 128 times. Each iteration rewrites one character in row 1.
3. **Self-modification.** Two writes per iteration go into row 10 and row 11, which are *code* cells. That is the "torsion", and it is why patching breaks things.
4. **Final check.** It compares row 1 with the bytes decoded from rows 2 and 3, one position at a time.

## Decoding one loop iteration

Instead of hand-tracing the path, I wrote a small symbolic evaluator. It follows the instruction pointer through one iteration and keeps the stack as strings, so `g` and `p` print as formulas. It gave this, with names I added:

```
i      = S1 % 32                     # position being rewritten
P      = row1[i-1]                   # previous char (wraps)
N      = row1[i+1]                   # next char (wraps)
S2new  = (S2*7 + T[...]) % 251       # T is a lookup into the program's own code rows
out    = (c*k  op  P*N + S2new + 63001) % 251
row1[i] = out
k      = out % 9 + 1                 # written into code cell (8,10) for the NEXT step
op     = '+' if out%2==0 else '-'    # written into code cell (4,11) for the NEXT step
S1    += 1
loop while S1 != 128
```

Here `c` is the old character at position `i`. The first step starts with `k = 3` and `op = +`, which are the values already in the source.

I misread the loop bound at first. I read `(2*7)*9+2` as 142, but it is 128. My first solver crashed with an index error on the state list, which is how I noticed. 128 steps is 4 full passes over the 32 characters.

## The key observations

- **`S2` does not depend on the input.** Its update only uses itself, the position, and fixed code cells. I could take the whole sequence from a trace of any run, so I never had to model the lookup table.
- **Every step can be undone.** 251 is prime, so multiplying by `k` (1 to 9) has an inverse mod 251.
- **The mutating `k` and `op` are easy to recover going backwards.** They come from the previous output byte. That byte sits at position `i-1`, which is exactly `P`, and it is unchanged in this step.
- **The `+63001` keeps everything positive.** `P*N` is at most 62500, so the interpreter's truncating `%` never goes negative.

## Solving

Starting from the 32 target bytes, I undo the 128 steps from last to first:

```python
rhs = (out - op*P*N - S2[j] - 63001) % 251
c   = rhs * pow(k, -1, 251) % 251
```

For the very first step (`j == 0`) I use `k = 3`, `op = +`.

Full script ([`solve.py`](solve.py)):

```python
import sys
import bftrace as t              # my copy of befunge.py with g/p logging

src = open('torsion.bf').read().split('\n')
row = lambda y: [ord(c) for c in src[y]]
r2, r3 = row(2), row(3)
target = [(r2[i+1]-65)*16 + (r3[i+1]-65) for i in range(32)]

# S2 does not depend on the input, so harvest it from any run
log = []
t.run('a'*32, log)
S2 = [l[3] for l in log if l[0]=='p' and l[1]==2 and l[2]==4][1:]   # skip the initial 137

R = target[:]
K = 63001
for j in range(127, -1, -1):
    i = j % 32
    P = R[(i-1) % 32]
    N = R[(i+1) % 32]
    out = R[i]
    if j == 0:
        k, op = 3, 1
    else:
        k  = P % 9 + 1
        op = 1 if P % 2 == 0 else -1
    rhs = (out - op*P*N - S2[j] - K) % 251
    R[i] = rhs * pow(k, -1, 251) % 251

print(bytes(R))
```

Output:

```
b'Shaastra{s3lf_r3wr1t1ng_0pc0d3s}'
```

## Checking it

I ran the real, untouched interpreter on the result:

```
$ printf '%s\n' 'Shaastra{s3lf_r3wr1t1ng_0pc0d3s}' | python3 befunge.py torsion.bf
Correct!
```

## Takeaways

- Do not patch a self-modifying program. Logging its reads and writes was much easier.
- A tiny symbolic stack evaluator turns unreadable Befunge into formulas.
- Check numeric constants twice. The 142 vs 128 mistake cost me one failed run.

The flag text reads "self rewriting opcodes", which matches what the checker does.
