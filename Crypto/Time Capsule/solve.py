#!/usr/bin/env python3
# Time Capsule - key is SHA256(str(unix_millis))[:16], AES-128-CBC, IV||CT.
# The note gives the sealing minute, so brute a few minutes of millisecond offsets.
import hashlib
from datetime import datetime, timezone, timedelta
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad

data = open("capsule.bin", "rb").read()
iv, ct = data[:16], data[16:]

# 28 Nov 2026, 23:47 IST (UTC+5:30)
ist = timezone(timedelta(hours=5, minutes=30))
base = int(datetime(2026, 11, 28, 23, 47, tzinfo=ist).timestamp() * 1000)

for delta in range(-300_000, 300_000):      # +/- 5 minutes in ms
    moment = base + delta
    key = hashlib.sha256(str(moment).encode()).digest()[:16]
    try:
        pt = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), 16)
    except ValueError:
        continue
    if b"Shaastra{" in pt:
        print(moment)
        print(pt.decode())
        break
