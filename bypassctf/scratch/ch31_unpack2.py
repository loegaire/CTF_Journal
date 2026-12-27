import struct
d = open('/home/thinh/ctf/bypassctf/scratch/ch31_archive.bin', 'rb').read()
txt = d[:1500].decode('latin1')
print(repr(txt[:1500]))
