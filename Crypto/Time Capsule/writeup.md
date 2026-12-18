# Time Capsule (Crypto) — Write-up

**Category:** Crypto  
**Points:** 100  
**Solves:** 0 (at time of solving)  
**Flag:** `Shaastra{time.is.not.a.secret.key.2b9f}`

## Challenge Description

> Arjun built a time-capsule app that needs no password: "the key is the moment you seal it". He sealed a message for his future self and left a note on his desk. Open it ten years early.  
> Flag format: `Shaastra{...}` (case-sensitive)

Provided files (inside `c1_time_capsule.zip`):
- `note.txt`
- `capsule.bin`
- `capsule.py`

## Analysis

### note.txt
```
Sealed the capsule backstage right after the Shaastra closing ceremony -
28 Nov 2026, the clock on my phone said 11:47 PM. Not opening it till 2036!
                                                            - Arjun, Chennai
```

### capsule.py
```python
#!/usr/bin/env python3
# Time capsule sealer. No passwords to forget - the key is the moment you seal it!
import hashlib, os, time
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad


def seal(message: bytes, out: str = "capsule.bin") -> None:
    moment = time.time_ns() // 1_000_000          # the exact millisecond of sealing
    key = hashlib.sha256(str(moment).encode()).digest()[:16]
    iv = os.urandom(16)
    ct = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(message, 16))
    open(out, "wb").write(iv + ct)


if __name__ == "__main__":
    seal(open("message.txt", "rb").read())
    print("sealed. see you in 10 years.")
```

Key derivation:
- Take the Unix timestamp in **milliseconds** (`time.time_ns() // 1_000_000`)
- `key = SHA-256(str(moment))[:16]`
- AES-128-CBC with random 16-byte IV
- Ciphertext stored as `IV || CT` in `capsule.bin` (160 bytes total → 16-byte IV + 144-byte ciphertext)

## Solution

1. Convert the given time (28 Nov 2026, 23:47 IST = UTC+5:30) to a Unix millisecond timestamp:

```python
from datetime import datetime, timezone, timedelta
ist = timezone(timedelta(hours=5, minutes=30))
dt = datetime(2026, 11, 28, 23, 47, 0, tzinfo=ist)
base = int(dt.timestamp() * 1000)   # 1795889820000
```

2. Brute-force a reasonable window around that minute (a few minutes is more than enough).

3. For each candidate `moment`:
   - Derive the AES key
   - Decrypt the ciphertext
   - Try to unpad and check for the flag prefix `Shaastra{`

Working Python snippet:

```python
from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad
import hashlib

with open("capsule.bin", "rb") as f:
    data = f.read()
iv, ct = data[:16], data[16:]

base = 1795889820000
for delta in range(-300000, 300000):  # ±5 minutes
    moment = base + delta
    key = hashlib.sha256(str(moment).encode()).digest()[:16]
    try:
        pt = unpad(AES.new(key, AES.MODE_CBC, iv).decrypt(ct), 16)
        if b"Shaastra{" in pt:
            print(moment, pt.decode())
            break
    except:
        pass
```

The correct millisecond is **1795889870721**.  
Decrypted plaintext:

```
Dear future me,
if you are reading this, the capsule worked. the code to claim the prize is
Shaastra{time.is.not.a.secret.key.2b9f}
- A
```

## Flag

```
Shaastra{time.is.not.a.secret.key.2b9f}
```
