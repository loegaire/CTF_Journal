import json, sys, os
sys.path.insert(0,'/home/thinh/ctf/bypassctf/scratch/34')
import chainlib
STATE='/home/thinh/ctf/bypassctf/scratch/34/state.json'
REC='/home/thinh/ctf/bypassctf/scratch/34/records'

def load_state():
    s=json.load(open(STATE))
    s.setdefault('seq_answers',{})
    return s
def save_state(s): json.dump(s, open(STATE,'w'), indent=1)

def prev_for(s, seq):
    if seq==1: return chainlib.INITIAL
    return '\n'.join(s['seq_answers'][str(seq-1)]).encode()

def decode_seq_ans(s, seq):
    prev=prev_for(s,seq)
    recs=chainlib.decode_seq(seq, prev)
    for j,r in enumerate(recs):
        json.dump(r, open(f'{REC}/seq{seq}_rec{j}.json','w'), indent=1, ensure_ascii=False)
    print('DECODED seq',seq,'records',len(recs),'prev_len',len(prev))
    for j,r in enumerate(recs):
        obs=r.get('observations',[])
        print('--- rec%d: %s'%(j, r.get('record')))
        print(r.get('specification',''))
        print('observations:', [(o.get('name'), (list(o['json'].keys()) if isinstance(o.get('json'),dict) else 'b64' if 'base64' in o else '?')) for o in obs])
    return recs

if __name__=='__main__':
    cmd=sys.argv[1]
    s=load_state()
    if cmd=='next':
        seq=int(sys.argv[2]) if len(sys.argv)>2 else s.get('next_seq')
        recs=decode_seq_ans(s,seq)
    elif cmd=='add':
        seq=sys.argv[2]; answers=json.load(open(sys.argv[3]))
        s['seq_answers'][seq]=answers; s['next_seq']=int(seq)+1; save_state(s)
        print('added',len(answers),'answers for seq',seq,'next_seq',s['next_seq'])
    elif cmd=='state': print(json.dumps(s, indent=1)[:3000])
