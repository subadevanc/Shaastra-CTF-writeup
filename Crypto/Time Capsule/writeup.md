# Time Capsule - crypto

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Flag:** `Shaastra{time.is.not.a.secret.key.2b9f}`

> Arjun built a time-capsule app that needs no password: "the key is the moment
> you seal it". He sealed a message and left a note on his desk. Open it ten
> years early.

Files: `note.txt`, `capsule.bin`, `capsule.py`.

## Reading the sealer

`capsule.py` makes the "no password" bit literal - the key *is* the timestamp:

```python
moment = time.time_ns() // 1_000_000          # unix time in milliseconds
key    = hashlib.sha256(str(moment).encode()).digest()[:16]
iv     = os.urandom(16)
ct     = AES.new(key, AES.MODE_CBC, iv).encrypt(pad(message, 16))
open(out, "wb").write(iv + ct)                 # capsule.bin = IV || CT
```

So the entire keyspace is "which millisecond did he hit enter". And the note on
the desk tells me the minute:

```
Sealed the capsule backstage right after the Shaastra closing ceremony -
28 Nov 2026, the clock on my phone said 11:47 PM.          - Arjun, Chennai
```

## Brute the minute

A minute is only 60,000 milliseconds, and I'm not even sure the phone clock is
exact, so I searched a +/-5-minute window around 23:47 IST. For each candidate
millisecond I derive the key, try to decrypt + unpad, and stop when I see the
flag prefix:

```bash
$ python3 solve.py
1795889870721
Dear future me,
if you are reading this, the capsule worked. the code to claim the prize is
Shaastra{time.is.not.a.secret.key.2b9f}
- A
```

Hit at millisecond `1795889870721`, about 50 s past the stated minute - phone
clock was a touch late. Script: [`solve.py`](solve.py) (needs `pycryptodome`).

## Takeaway

A timestamp is not a key. Milliseconds in a known minute is ~60k guesses, which
is nothing - low entropy no matter how long the capsule is "sealed".
