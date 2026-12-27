import struct, json, zlib

d = open('/home/thinh/ctf/bypassctf/scratch/ch31_archive.bin', 'rb').read()
print("len", len(d), "magic", d[:8])
print(d[:1024].decode('latin1').replace('\x00', '.')[:1200])
