import json, hashlib, struct, hmac, zlib, base64
j = json.load(open('/home/thinh/ctf/bypassctf/artifacts/reservoir.txt'))
nb = j["notebook"]; salt = bytes.fromhex(nb["salt"]); pages = nb["pages"]
prev = open('/home/thinh/ctf/bypassctf/scratch/ch52_n20_answer.txt').read().strip()
p = pages[20]
key = hashlib.sha256(prev.encode() + salt).digest()
body = base64.b64decode(p["body"])
stream = b""; ctr = 0
while len(stream) < len(body):
    stream += hmac.new(key, struct.pack(">H", 21) + struct.pack(">I", ctr), hashlib.sha256).digest(); ctr += 1
out = zlib.decompress(bytes(a ^ b for a, b in zip(body, stream)))
print("sha ok:", hashlib.sha256(out).hexdigest() == p["sha256"])
print("FLAG:", out.decode())
open('/home/thinh/ctf/bypassctf/scratch/ch52_flag.txt', 'wb').write(out)
