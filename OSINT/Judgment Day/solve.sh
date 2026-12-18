#!/usr/bin/env bash
# Judgment Day - resume -> GitHub Dave-Synthmort/genesis. Vault key is DAY_ZERO as
# DDMMYYYY (29081997). The .env was committed then deleted ("oops"); pull it from
# history and unseal with the project's own vault module.
set -e
git clone https://github.com/Dave-Synthmort/genesis.git
cd genesis

# find and dump the deleted .env from history
git log --all --oneline -- .env
git show 55a22ca -- .env            # -> sealed:1997082902140000...

python3 -m genesis.vault 29081997 \
  'sealed:1997082902140000d2a6c0de008849eae297b2ef60329a83ba6c300ea10642924b01e9c36f2d7d0376257c897b13a44d203382ae2da68c471d65bdee1e'
# -> Shaastra{end.of.the.world.secret}
