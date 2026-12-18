# Judgment Day - OSINT

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Flag:** `Shaastra{end.of.the.world.secret}`

## Following the trail

The challenge gives a resume (`resume.pdf`). The only external link on it is a
GitHub profile, `Dave-Synthmort`. Its pinned repo `genesis` is an "agent
orchestrator", and the README casually mentions it was formerly called
**TECHCOM** and points at `genesis/config.py` and `genesis/vault.py`.

Two things lined up:

- `config.py` sets `DAY_ZERO = 1997-08-29T02:14:00` - same as the candidate's
  resume birthday, 29 Aug 1997. (Also the Judgment Day date from Terminator,
  hence the challenge name.)
- `vault.py` says its unseal key is a date in `DDMMYYYY` format.

So the key is `29081997`.

## Digging the deleted secret out of history

The sealed blob isn't in the current checkout. `git log` showed a commit adding
`.env` and a later one literally named `oops` deleting it - classic. I pulled it
straight from history:

```bash
git clone https://github.com/Dave-Synthmort/genesis.git
cd genesis
git log --all --oneline -- .env
git show 55a22ca -- .env
```

which gives:

```text
sealed:1997082902140000d2a6c0de008849eae297b2ef60329a83ba6c300ea10642924b01e9c36f2d7d0376257c897b13a44d203382ae2da68c471d65bdee1e
```

## Unsealing

`vault.py` does PBKDF2-HMAC-SHA256 with a baked-in salt and round count, so I
just fed the key and blob to its own module rather than reimplementing it:

```bash
python3 -m genesis.vault 29081997 \
  'sealed:1997082902140000...bdee1e'
# Shaastra{end.of.the.world.secret}
```

All of it in [`solve.sh`](solve.sh). The confidential project is TECHCOM, later
rebranded Genesis.
