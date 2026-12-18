# Judgment Day — OSINT write-up

**Flag:** `Shaastra{end.of.the.world.secret}`

## Follow the resume link

The resume links to the fictional candidate's GitHub profile, `Dave-Synthmort`. Its pinned `genesis` repository describes a goal-pursuing agent orchestrator with planning, self-reflection, and recursive agent spawning. The README says it was formerly named **TECHCOM** and points to `genesis/config.py` and `genesis/vault.py` for further clues.

The repository's configuration sets `DAY_ZERO` to `1997-08-29T02:14:00`, matching the candidate's resume birth date of 29 August 1997. The vault implementation documents its unseal key as a date in `DDMMYYYY` format, so the key is `29081997`.

## Recover the deleted `.env`

The ciphertext is not in the current checkout. It appears in the public Git history, in a commit that adds `.env` and a later commit named `oops` that deletes it. Clone the linked repository and inspect the history:

```bash
git clone https://github.com/Dave-Synthmort/genesis.git
cd genesis
git log --all --oneline -- .env
git show 55a22ca -- .env
```

The deleted file contains this sealed value:

```text
sealed:1997082902140000d2a6c0de008849eae297b2ef60329a83ba6c300ea10642924b01e9c36f2d7d0376257c897b13a44d203382ae2da68c471d65bdee1e
```

The vault module uses PBKDF2-HMAC-SHA256 with its embedded salt and round count. Run its unseal routine with the date key:

```bash
python3 -m genesis.vault 29081997 \
  'sealed:1997082902140000d2a6c0de008849eae297b2ef60329a83ba6c300ea10642924b01e9c36f2d7d0376257c897b13a44d203382ae2da68c471d65bdee1e'
```

## Result

Decryption returns `Shaastra{end.of.the.world.secret}`. The repository evidence identifies the confidential project as **TECHCOM**, later presented publicly as **Genesis**.
