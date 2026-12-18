# Shaastra — OSINT: Scan Mania

**Flag:** `Shaastra{Th!s_1s_the_fl@g}`

## Disk triage

The challenge archive contains a single 100 MiB disk image, `diskkkk.img`. Its MBR identifies a Linux partition beginning at sector 2048. Mounting that partition read-only reveals documents, desktop files, music, and two files under `Pictures`:

```text
Pictures/flag
Pictures/window.png
```

The filenames are misleading. Both files are HEIF images, despite one having no extension and the other ending in `.png`. Convert them to viewable images with a HEIF decoder, for example:

```bash
heif-convert Pictures/flag flag.jpg
heif-convert Pictures/window.png window.jpg
```

The `flag` photo shows a handwritten suffix. It reads `_the_fl@g}`.

## Recover the flag prefix from EXIF

The `window.png` photo contains an EXIF `OwnerName` field with a Base64 string:

```text
Vm14U1MySXlSa2RpUm14VllXdEtjVmxzVmxwTk1WcHlXa2MxYUZJd01UUlVNR2h2WVcxU05rMUVhejA9
```

Decode the value repeatedly. Each result is another Base64 string until the final text appears:

```text
VmxSS2IyRkdiRmxVYWtKcVlsVlpNMVpyWkc1aFIwMTRUMGhvYW1SNk1Eaz0=
VlRKb2FGbFlUakJqYlVZM1ZrZG5hR014T0hoamR6MDk=
VTJoaFlYTjBjbUY3VkdnaGMxOHhjdz09
U2hhYXN0cmF7VGghc18xcw==
Shaastra{Th!s_1s
```

The EXIF value gives the flag prefix, `Shaastra{Th!s_1s`. Appending the handwritten suffix from the other photo completes the flag.

## Flag

```text
Shaastra{Th!s_1s_the_fl@g}
```
