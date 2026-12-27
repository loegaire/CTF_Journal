import struct, sys, json
path=sys.argv[1]
raw=open(path,'rb').read()
pos=12; chunks={}
while pos+8<=len(raw):
    cid=raw[pos:pos+4].decode('ascii','replace'); csz=struct.unpack('<I',raw[pos+4:pos+8])[0]
    chunks[cid]=raw[pos+8:pos+8+csz]; pos+=8+csz+(csz%2)
print("chunks:", {k:len(v) for k,v in chunks.items()})
if 'nrly' in chunks:
    print("nrly:", chunks['nrly'].decode('utf-8','replace'))
if 'nIDX' in chunks:
    print("nIDX:", chunks['nIDX'][:400].decode('utf-8','replace'))
