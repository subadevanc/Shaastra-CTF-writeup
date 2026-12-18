# DYnasty - pwn

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Service:** `34.100.195.217:5000`
**Flag:** `Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}`

## First look

64-bit PIE, not stripped. Opening it in Ghidra, the vulnerable function reads two
strings into the same 64-byte stack buffer with bare `%s`, and - the give-away -
between the two reads it does `printf(buf)` with my first input as the *format
string*. So I get a format-string leak first, then a classic overflow on the
second read.

```bash
$ file dynasty
ELF 64-bit LSB pie executable, x86-64, dynamically linked, not stripped
$ checksec --file=./dynasty
# PIE enabled, canary not present on the vuln frame
```

There's also a hidden `_Z2pfv` at offset `0x1169` that just runs
`cat D_A_flag.txt`. No shellcode needed, I just have to return into it.

## Layout

The buffer is at `rbp-0x40`, so saved RIP is `0x40 + 8 = 72` bytes in. That's the
overflow distance.

## Leaking PIE

PIE means I need a runtime address first. Walking the stack with `%N$p` I found
that `%26$p` prints a pointer into `.fini_array` at PIE offset `0x3da8`.
Subtract and I've got the base:

```
base = leak - 0x3da8
```

## The ret2win

Returning straight into `_Z2pfv` segfaulted inside `system` - the usual
`movaps` 16-byte alignment issue. Dropping one extra `ret` gadget (`0x10d8`)
before it fixes the alignment. Final chain:

```
72 * 'A'  +  (base+0x10d8)  +  (base+0x1169)
```

Sending that on the second read gives the flag. Full exploit:
[`solve.py`](solve.py).

```
$ python3 solve.py
... Shaastra{th3_n0rth_r3m3mb3rs_3v3ry_r3turn_4ddr3ss}
```
