import sys, json, hashlib, copy
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/21')
import chain
prev=open('seq51_textile_answer.txt').read().strip()+"\n"+open('seq51_trail_answer.txt').read().strip()
blocks=chain.get_seq(52,prev)
fd={n:d for n,d in blocks[0][1]}
obs=json.loads(fd['observations.json'])
state={k:bytes.fromhex(v) for k,v in obs['initial'].items()}
snaps={}
j=sorted(obs['journal'],key=lambda e:e[0])
errs=0
for e in j:
    num,op=e[0],e[1]
    if op=='checkpoint':
        snaps[e[2]]=copy.deepcopy(state)
    elif op=='rollback':
        if e[2] not in snaps:
            print("rollback to unknown",e); errs+=1
        else:
            state=copy.deepcopy(snaps[e[2]])
    elif op=='rename':
        old,new=e[2],e[3]
        if old not in state:
            print("rename missing",e); errs+=1
        else:
            state[new]=state.pop(old)
    elif op=='xor':
        name,off,hexv=e[2],e[3],e[4]
        if name not in state:
            print("xor missing",e); errs+=1
        else:
            b=bytearray(state[name]); mask=bytes.fromhex(hexv)
            if off+7>len(b):
                print("xor overflow",e,"len",len(b)); errs+=1
                continue
            for i in range(7): b[off+i]^=mask[i]
            state[name]=bytes(b)
    else:
        print("unknown op",e); errs+=1
print("errors",errs)
tgt=obs['target']
print("target present:",tgt in state)
print("keys:",len(state),sorted(state.keys()))
if tgt in state:
    hx=state[tgt].hex()
    print("target hex:",hx)
    print("len",len(hx))
    print("sha:",hashlib.sha256(hx.encode()).hexdigest())
    print("want:",obs['answer_sha256'])
    print("match:",hashlib.sha256(hx.encode()).hexdigest()==obs['answer_sha256'])
    open('seq52_rollback_answer.txt','w').write(hx+"\n")
# also print all state as info
for k in sorted(state):
    print(k,len(state[k]),state[k][:24].hex())
