import sys; sys.path.insert(0, "/home/thinh/ctf/bypassctf/scratch/29")
import json, hashlib
from chainlib import unseal, parse_record

def load_answers(seq):
    return open(f'answers_{seq}.txt').read()

def try_show(seq, prev):
    plain = unseal(seq, prev.encode('utf-8'))
    title, arts = parse_record(seq, plain)
    print(f"=== record {seq}: title={title!r} articles={len(arts)} plain_len={len(plain)}")
    for i,a in enumerate(arts):
        print(f"  [{i}] {a['name']}")
        print("      text:", a['text'][:300].replace('\n',' | '))
        if a['obs']:
            for blk in a['obs']:
                j=blk.get('json') if isinstance(blk,dict) else None
                if isinstance(j,dict):
                    print("      json keys:", list(j.keys()))
                    if 'answer_sha256' in j: print("      answer_sha256:", j['answer_sha256'])
                else:
                    print("      block:", str(blk)[:200])
    return plain, title, arts

if __name__ == '__main__':
    seq = int(sys.argv[1]); prevfile = sys.argv[2]
    prev = open(prevfile).read()
    plain, title, arts = try_show(seq, prev)
    open(f'chunk{seq}_plain.bin','wb').write(plain)
    open(f'chunk{seq}_plain.txt','w').write(plain.decode('utf-8'))
