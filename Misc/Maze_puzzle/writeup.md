# Maze_puzzle - Shaastra CTF Prelims Round 2

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Category:** misc
**Points:** ~95 (8 solves)
**Flag:** `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}`

## The challenge

> You wake up inside a dark labyrinth with no map and no binary - only a live
> terminal to the server. Navigate step by step using `w`, `s`, `a`, `d`, and pay
> close attention to every response you get back. Some directions are blocked by
> walls, others let you move forward and backtrack, and certain wrong turns will
> end your run on the spot. Find a safe route to the exit to claim the flag.
>
> `nc 34.14.161.157 5002`

No binary, no map. You're literally feeling your way through a dark maze over a
socket, and some tiles kill you.

## Poking at it

First thing I did was just connect and mash the four keys to see what the server
talks like:

```
$ nc 34.14.161.157 5002
You wake up inside a dark labyrinth. Navigate using w/s/a/d.
Start. (exits: 1)
Move> w
Blocked by a wall.
Move> s
Blocked by a wall.
Move> a
Blocked by a wall.
Move> d
Moved. (exits: 2)
Move>
```

So the protocol is dead simple, three kinds of reply:

- `Blocked by a wall.` -> nothing happens, you stay put. **Safe.**
- `Moved. (exits: N)` -> you stepped one cell over; `N` is how many open
  passages that new cell has (including the one you came from).
- ...and a third reply I hadn't seen yet: the "end your run" one. If you step on a
  bad tile the connection just dies.

The `(exits: N)` counter is the only sense you have. At the start cell only `d`
works (exits: 1). After moving right you're in a cell with exits: 2 - one of
those is the way back.

## The annoying part

Two things make this more than a hand-walk:

1. **Some moves are fatal and you don't know which until you try.** When you die,
   the run is over - you have to reconnect and start from the entrance again.
2. **The server rate-limits connections.** Reconnecting too fast gives
   `Connection refused`, so every reconnect needs a retry-with-backoff loop.

Doing this by hand means re-walking the whole safe prefix after every death,
which is miserable. So I let a script carry the map in its head instead.

## The approach: DFS with reconnect-on-death

Classic depth-first maze search, with a twist for the "death = lose the
session" rule:

- Track my position as `(x, y)` coordinates (`w/s/a/d` = up/down/left/right).
- Keep a `visited` set so I never walk back into a cell I've already been - that
  kills loops and keeps the search finite.
- Keep `path` = the exact sequence of good moves from the entrance to where I am
  right now.
- At each cell try `w, s, a, d` in order:
  - **wall** -> ignore, try the next direction.
  - **moved** -> record the new cell, recurse into it, and when that subtree is
    exhausted, step back the opposite way (backtracking is allowed by the rules).
  - **death** -> remember `(x, y, dir)` as deadly, **reconnect**, replay `path` to
    get back to exactly where I was, and carry on with the next direction.
  - **flag** -> done.

Because the script remembers every deadly tile, a death is only ever paid for
once. The reconnect just quietly replays the known-good prefix and picks up where
it left off.

## The solver

Full script in [`solve.py`](solve.py):

```python
import socket, time

HOST, PORT = '34.14.161.157', 5002
DELTA = {'w': (0, -1), 's': (0, 1), 'a': (-1, 0), 'd': (1, 0)}
OPP   = {'w': 's', 's': 'w', 'a': 'd', 'd': 'a'}

def connect():
    for _ in range(30):                 # the service rate-limits; back off and retry
        try:
            s = socket.socket(); s.settimeout(8); s.connect((HOST, PORT)); return s
        except Exception:
            time.sleep(1.0)
    raise SystemExit("no connect")

def recv_until_prompt(s):
    buf, t = '', time.time()
    while time.time() - t < 8:
        try:
            d = s.recv(65535).decode('latin1')
        except socket.timeout:
            break
        if not d:
            break
        buf += d
        if 'Move>' in buf or 'Shaastra{' in buf:
            break
    return buf

def send(s, mv):
    s.sendall((mv + '\n').encode())
    return recv_until_prompt(s)

def classify(r):
    if 'Shaastra{' in r: return 'flag'
    if 'Blocked'   in r: return 'wall'
    if 'Moved'     in r: return 'moved'
    return 'death'

deadly  = set()        # (x, y, dir) tiles we learned the hard way
path    = []           # good moves from start -> current cell
pos     = (0, 0)
visited = {(0, 0)}
flag    = [None]

s = connect(); recv_until_prompt(s)     # eat the banner

def new_session():
    """Died. Reconnect and replay the safe prefix to get back where we were."""
    global s
    s = connect(); recv_until_prompt(s)
    for mv in path:
        send(s, mv)

def dfs():
    global pos
    for mv in 'wsad':
        if flag[0]: return
        x, y = pos
        if (x, y, mv) in deadly: continue
        dx, dy = DELTA[mv]; nxt = (x + dx, y + dy)
        if nxt in visited:  continue

        c = classify(send(s, mv))
        if c == 'flag':  return
        if c == 'wall':  continue
        if c == 'death':
            deadly.add((x, y, mv))
            new_session()
            continue

        # moved: descend, then step back out
        visited.add(nxt); path.append(mv); pos = nxt
        dfs()
        if flag[0]: return
        send(s, OPP[mv])                # backtrack is always safe
        path.pop(); pos = (x, y)

dfs()
print("PATH:", ''.join(path))
```

## Result

It walked the maze, hit a few lethal tiles, silently reconnected each time, and
eventually stepped onto the exit:

```
Exit reached! Flag: Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}
```

The safe route from entrance to exit:

```
d d s s s s d d d d d d s s d d d d s s s s
```

Mostly "go right, go down" - a fairly straight path once you ignore the traps,
which is exactly why letting the script eat the deaths was so much comfier than
doing it by hand.

**Flag:** `Shaastra{y0u_3sc4p3d_th3_gl4d3_n0w_run_m4z3_runn3r}`
