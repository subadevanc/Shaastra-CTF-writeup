# Laggy Tetris - Shaastra CTF Prelims Round 2

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Category:** web
**Points:** 467 (0 solves at the time)
**Flag:** `Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}`

## The challenge

> The arcade cabinet in the back room has a terrible link to its controller: it
> only reads your buttons once every two seconds, but it reads *everything* you
> pressed. The house rules say clear 50 lines before the cabinet gets bored of
> you. Nobody has managed it by hand.
>
> Cabinet: http://34.100.195.217:8081

A Tetris cabinet with 2-second input lag, and a source tarball
(`laggy-tetris-dist.tar.gz`). "Nobody by hand" is the whole point - this is a bot
challenge dressed up as a game.

## Reading the source first

The tarball is a Rust workspace: an `engine` crate (pure rules) and an `axum`
`server`. A few things jump out of `server/src/main.rs` and `engine/src/lib.rs`:

- **The game is fully deterministic:** `replay(seed, windows) -> Game`. Give it
  the same seed and the same list of per-window action strings and you always get
  the same board.
- **`/api/start`** returns a signed `token`, the opening **`deal`** (the first 6
  bags = 42 pieces, as a string), a **`scores`** array, the rules, and crucially
  the seed is *derived by HMAC and never sent to you*.
- **`/api/play`** takes `{token, windows}` where each window is up to 64 actions
  from `LRXZDH` (left, right, rotate CW/CCW, soft-drop, hard-drop). It replays and
  tells you the board, line count, and - on a win - the **flag**.
- Rules: **15 windows** (2 s each = 30 s), **64 actions/window**, clear **50
  lines**, and a **garbage row is injected after every 2nd window**.

Two details decide everything:

1. **One window can place many pieces.** `H` (hard drop) locks the current piece
   and immediately spawns the next, so a single 64-action window can place a dozen
   pieces. The "lag" just means you have to pre-plan each 2-second batch.

2. **That `scores` array is a gift.** In the engine:

   ```rust
   let scores: Vec<u64> = (0..LEAKED_SCORES).map(|_| rng.next() >> 12).collect();
   ```

   The "high-score table" is literally the **first four raw outputs of the RNG**,
   with only the low 12 bits chopped off. The RNG is `xorshift128+`. That's not
   flavour text - it's the intended leak.

## Why you need the RNG

Clearing 50 lines means roughly 125 well-packed pieces (50x10/4). The `deal` only
gives you 42. The rest come from future 7-bags, and the **garbage hole positions**
also come from the same RNG (`self.rng.below(W)`). So if I can recover the RNG
state, I know *every future piece and every garbage hole* and can solve the board
offline. If I can't, I'm flying blind past piece 42 - and `/api/play` refuses to
act as a piece oracle (committed windows are frozen).

So the plan is:

1. Crack `xorshift128+` from the 4 leaked outputs.
2. Port the engine to Python and solve for a 50-line clear offline.
3. Replay the winning windows against the live server, respecting the timing.

## Step 1 - cracking xorshift128+ with Z3

`xorshift128+` has 128 bits of state. Four leaked outputs give 4x52 = 208 known
bits - more than enough. The output is `new_s1 + s0` (a 64-bit add), which is
non-linear, so instead of hand-rolling algebra I just threw it at Z3: model four
`next()` steps symbolically and constrain the top 52 bits of each output to the
leaked value.

```python
import z3
def step(a, b):                      # one next(): state (a,b) -> (b, ns1), output ns1+b
    t = a ^ (a << 23)
    ns1 = t ^ b ^ z3.LShR(t, 18) ^ z3.LShR(b, 5)
    return b, ns1, ns1 + b

s0, s1 = z3.BitVec('s0', 64), z3.BitVec('s1', 64)
sol, a, b = z3.Solver(), s0, s1
for i in range(4):
    a, b, out = step(a, b)
    sol.add(z3.LShR(out, 12) == scores[i])   # top 52 bits
assert sol.check() == z3.sat
S0, S1 = sol.model()[s0].as_long(), sol.model()[s1].as_long()
```

Z3 returns `sat` in a couple of seconds. To be sure the recovered state is *the*
state (not just a collision on 4 truncated outputs), I regenerate the opening
`deal` from it and compare to what the server sent:

```
rng recovered & deal verified   # all 42 pieces match
```

Exact match - the RNG is mine. Now my Python `Game(S0, S1)` is a bit-for-bit
mirror of the server, garbage holes and all.

## Step 2 - a faithful engine port + a Tetris bot

I ported `engine/lib.rs` to Python verbatim: the SRS rotation + kick tables, the
7-bag generator, line clears, and the end-of-window gravity/garbage logic. The
self-test is "regenerate the deal," which passes.

Then an ordinary Tetris AI, because the AI doesn't have to be clever - it has to
be *relentless about keeping the stack low*, which is exactly what survives 7
garbage rows. For each piece I try every rotation and every target column, drop
it, and score the resulting board with the well-known **El-Tetris** weights:

```
score = -0.510066*aggregate_height
        + reward*lines_cleared
        - 0.6*holes
        - 0.284483*bumpiness
```

Pieces get packed into a window until the next placement would blow the 64-action
budget, then the window is flushed and the engine applies gravity + garbage. The
garbage rows are actually *helpful* - each is 9/10 filled, so dropping one piece
into its hole clears a whole line.

```
win 1: lines=2  ...
win 2: lines=11 garbage=1
...
win 9: lines=50 status=won
FINAL status won lines 50 windows 9   (553 actions total)
```

Fifty lines in **9 of the 15 windows**. Comfortable.

## Step 3 - replaying it live

The only live constraint is timing: `/api/play` rejects a submission of *n*
windows until about `nx2 s - 0.5 s` has elapsed since the token was issued. So the
live script is just: start a session, crack its RNG, solve, sleep until the window
clock has caught up, then POST all the windows at once.

```python
st, resp = post("/api/start", {})
S0, S1   = recover(resp['scores'])          # Z3, ~2s
assert deal_matches(S0, S1, resp['deal'])
windows, g = solve(S0, S1)                   # offline, wins
sleep_until(len(windows)*2 - 0.5 + margin)   # respect the lag budget
st2, out = post("/api/play", {"token": resp['token'], "windows": windows})
print(out['flag'])
```

Response:

```json
{ "status": "won", "lines": 50, "windows": 8,
  "flag": "Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}" }
```

## Flag

```
Shaastra{n3v3r_g0nn4_g1v3_y0u_4n_I_p13c3}
```

A Rickroll - *"never gonna give you an I piece"* - and a fair summary of the box:
it leaks its RNG in the scoreboard, so the "unbeatable by hand" cabinet becomes a
deterministic puzzle you solve on your laptop and play back perfectly.

**Scripts:** `recover.py` (Z3 state recovery) and `live.py` (start -> crack ->
solve -> submit) are in this folder and runnable. `engine.py` (a line-for-line
port of the Rust `engine` crate) and `solver.py` (the El-Tetris bot) are the two
`live.py` imports - see `README.md` here for how they fit together.
