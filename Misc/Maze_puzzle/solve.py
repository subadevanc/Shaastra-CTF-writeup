#!/usr/bin/env python3
# Maze_puzzle - DFS over a blind maze via nc. Replies: wall (safe, stay),
# moved (exits:N), death (socket dies). Remember deadly tiles, reconnect on death
# and replay the known-good prefix. Backtracking is allowed.
import socket, time

HOST, PORT = "34.14.161.157", 5002
DELTA = {"w": (0, -1), "s": (0, 1), "a": (-1, 0), "d": (1, 0)}
OPP = {"w": "s", "s": "w", "a": "d", "d": "a"}


def connect():
    for _ in range(30):                     # service rate-limits; back off
        try:
            s = socket.socket(); s.settimeout(8); s.connect((HOST, PORT)); return s
        except Exception:
            time.sleep(1.0)
    raise SystemExit("no connect")


def recv_until_prompt(s):
    buf, t0 = "", time.time()
    while time.time() - t0 < 8:
        try:
            d = s.recv(65535).decode("latin1")
        except socket.timeout:
            break
        if not d:
            break
        buf += d
        if "Move>" in buf or "Shaastra{" in buf:
            break
    return buf


def send(s, mv):
    s.sendall((mv + "\n").encode())
    return recv_until_prompt(s)


def classify(r):
    if "Shaastra{" in r: return "flag"
    if "Blocked" in r:   return "wall"
    if "Moved" in r:     return "moved"
    return "death"


deadly, path, pos, visited, flag = set(), [], (0, 0), {(0, 0)}, [None]
s = connect(); recv_until_prompt(s)


def new_session():
    global s
    s = connect(); recv_until_prompt(s)
    for mv in path:
        send(s, mv)


def dfs():
    global pos
    for mv in "wsad":
        if flag[0]: return
        x, y = pos
        if (x, y, mv) in deadly: continue
        dx, dy = DELTA[mv]; nxt = (x + dx, y + dy)
        if nxt in visited: continue
        c = classify(send(s, mv))
        if c == "flag": return
        if c == "wall": continue
        if c == "death":
            deadly.add((x, y, mv)); new_session(); continue
        visited.add(nxt); path.append(mv); pos = nxt
        dfs()
        if flag[0]: return
        send(s, OPP[mv]); path.pop(); pos = (x, y)


dfs()
print("PATH:", "".join(path))
