# Scan Mania - OSINT / forensics

*Challenge prompt: [question.md](question.md) - [screenshot](question.jpg)*


**Flag:** `Shaastra{Th!s_1s_the_fl@g}`

The archive is a single 100 MiB disk image, `diskkkk.img`.

## Mounting it

`fdisk` showed one Linux partition starting at sector 2048, so I loop-mounted it
read-only at the right offset:

```bash
fdisk -l diskkkk.img          # partition 1 starts at sector 2048
sudo mount -o ro,loop,offset=$((2048*512)) diskkkk.img /mnt/scan
```

Poking around, the interesting stuff is under `Pictures/`:

```bash
$ ls /mnt/scan/Pictures
flag  window.png
```

The names are a troll - `file` says both are actually HEIF images, regardless of
the extension (or lack of one):

```bash
$ file /mnt/scan/Pictures/*
flag:       ISO Media, HEIF
window.png: ISO Media, HEIF
```

## The two halves

I converted both to something viewable:

```bash
heif-convert /mnt/scan/Pictures/flag       flag.jpg
heif-convert /mnt/scan/Pictures/window.png window.jpg
```

- `flag.jpg` is a photo of **handwriting**: the suffix `_the_fl@g}`.
- `window.jpg` had nothing visible, so I checked its metadata. The EXIF
  `OwnerName` field held a long base64 string:

```bash
$ exiftool -OwnerName /mnt/scan/Pictures/window.png
Owner Name : Vm14U1MySXlSa2RpUm14VllXdEtjVmxzVmxwTk1WcHlXa2MxYUZJd01UUlVNR2h2WVcxU05rMUVhejA9
```

## Peeling the base64

It's base64 wrapped several times. I just kept decoding until it stopped being
base64:

```bash
$ python3 solve.sh   # or the inline loop
...
U2hhYXN0cmF7VGghc18xcw==
Shaastra{Th!s_1s
```

So the prefix is `Shaastra{Th!s_1s`. Glue the handwritten suffix on:

```
Shaastra{Th!s_1s  +  _the_fl@g}  =  Shaastra{Th!s_1s_the_fl@g}
```

Mount + convert + decode loop all in [`solve.sh`](solve.sh).
