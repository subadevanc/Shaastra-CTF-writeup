#!/usr/bin/env bash
# Scan Mania - mount the disk image, both Pictures files are HEIF (misleading
# names). flag photo = handwritten suffix. window.png EXIF OwnerName = base64
# chain decoding to the flag prefix.
set -e
IMG=diskkkk.img

# partition starts at sector 2048 -> offset 2048*512
sudo mkdir -p /mnt/scan
sudo mount -o ro,loop,offset=$((2048*512)) "$IMG" /mnt/scan
ls -l /mnt/scan/Pictures           # flag  window.png  (both actually HEIF)

# render the photos
heif-convert /mnt/scan/Pictures/flag       flag.jpg      # suffix: _the_fl@g}
heif-convert /mnt/scan/Pictures/window.png window.jpg

# pull the EXIF OwnerName base64 and peel it
B64=$(exiftool -s3 -OwnerName /mnt/scan/Pictures/window.png)
python3 - "$B64" <<'PY'
import base64, sys
s = sys.argv[1]
while True:
    try:
        d = base64.b64decode(s, validate=True).decode()
    except Exception:
        break
    print(d)
    s = d
PY
# prefix Shaastra{Th!s_1s  +  suffix _the_fl@g}  ->  Shaastra{Th!s_1s_the_fl@g}
