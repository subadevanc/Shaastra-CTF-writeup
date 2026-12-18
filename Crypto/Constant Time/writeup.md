# Constant Time

**Category:** Crypto  
**Challenge:** Constant Time  
**Points:** 300  
**Archive:** `c2_constant_time.zip`  
**Flag:** `Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}`

## Files

The archive has:

```text
ct aes.py
memo.txt
memo.txt.enc
vault.txt.enc
```

`ct aes.py` is a custom AES using ECB mode with PKCS#7 padding. `memo.txt` is given in plaintext along with its encryption, and `vault.txt.enc` is what we need to open.

## Implementation flaw

The custom AES implementation replaced the AES S-box with this function:

```python
def sbox(x):
    return x ^ rotl8(x, 1) ^ rotl8(x, 2) ^ rotl8(x, 3) ^ rotl8(x, 4) ^ 0x63
```

This is only the affine part of the AES S-box. The multiplicative inverse in `GF(2^8)` was removed. The inverse is the nonlinear part of the AES S-box, so the replacement is affine over `GF(2)`.

The remaining AES operations are also affine or linear over `GF(2)`:

- `ShiftRows` is a byte permutation.
- `MixColumns` is a linear transformation.
- `AddRoundKey` is XOR with a constant.
- The key schedule uses the same affine S-box.

As a result, encryption is an affine function of the plaintext:

```text
E_K(P) = L(P) XOR M(K) XOR c
```

Here, `L` is a fixed linear transformation that does not depend on the key. The terms `M(K)` and `c` are constant for a given key and implementation.

## Cancelling the unknown key

Both the public memo and the vault were encrypted with the same key. For a memo block `P_m` and vault block `P_v`:

```text
C_m = L(P_m) XOR M(K) XOR c
C_v = L(P_v) XOR M(K) XOR c
```

XORing the ciphertexts cancels the unknown key-dependent term and the affine constant:

```text
C_v XOR C_m = L(P_v XOR P_m)
```

The memo is public, so both `P_m` and `C_m` are known. This gives enough information to recover each vault plaintext block without recovering the key.

## Building the linear transformation

The transformation `L` was constructed by using an all-zero AES key and evaluating the encryption function on:

1. The all-zero plaintext block, to obtain the affine baseline.
2. Each of the 128 plaintext blocks containing one set bit.

For each unit vector `e_i`, the corresponding matrix column is:

```text
L(e_i) = E_0(e_i) XOR E_0(0)
```

The resulting 128 by 128 binary matrix was checked against additional random plaintext blocks. The matrix was invertible over `GF(2)`.

## Recovering the vault

For each encrypted vault block, compute:

```text
D_i = C_vault[i] XOR C_memo[0]
X_i = L_inverse(D_i)
P_vault[i] = X_i XOR P_memo[0]
```

The first public memo block is used as the known plaintext reference. Applying the inverse matrix to all vault blocks produced:

```text
PRIVATE // prize vault release code
code: Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}
do not forward.
\x02\x02
```

Removing the PKCS#7 padding gives the final plaintext and flag.

## Root cause

The implementation removed AES's only nonlinear component and assumed the affine transform alone was a secure replacement for the S-box. This turned the block cipher into a key-dependent affine transformation. Reusing the key across a known plaintext and a secret plaintext then made the unknown key cancel through XOR.

A secure implementation should use a standard, reviewed AES library with the complete AES S-box and a secure authenticated mode such as AES-GCM. ECB mode should not be used for sensitive data.

## Flag

```text
Shaastra{no.inverse.no.nonlinearity.no.secret.a6d3}
```
