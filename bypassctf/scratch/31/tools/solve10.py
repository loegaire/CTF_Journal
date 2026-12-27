import sys, json, hashlib
from collections import Counter, defaultdict
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/31/tools')
import lib

byseq = lib.load('/home/thinh/ctf/bypassctf/scratch/31/data/archive.bin')
state = json.load(open('/home/thinh/ctf/bypassctf/scratch/31/state.json'))
cs = lib.parse(lib.decrypt(byseq, 10, '\n'.join(state['9']).encode(), b'BA'))

# ---------- record 0: Sable Grammar ----------
pc = json.loads(cs[0][1]['parallel-corpus.json']); ex = pc['examples']; queries = pc['queries']
def roles(e):
    t = e['gloss'][5]; ws = e['utterance'].split()
    if t == 'present': return ws[0], ws[1], ws[2]
    if t == 'past': return ws[2], ws[0], ws[1]
    if t == 'future': return ws[1], ws[2], ws[0]
subj = defaultdict(Counter); obj = defaultdict(Counter); verb = defaultdict(Counter)
for e in ex:
    S, O, V = roles(e)
    if e['gloss'][0] != '?': subj[S[2:-2]][e['gloss'][0]] += 1
    if e['gloss'][3] != '?': obj[O[2:-2]][e['gloss'][3]] += 1
    if e['gloss'][2] != '?': verb[V[:-2]][e['gloss'][2]] += 1
print('stems', len(subj), len(obj), len(verb), 'conflicts', sum(1 for d in (subj,obj,verb) for k,v in d.items() if len(v)>1))
sm = {k: v.most_common(1)[0][0] for k, v in subj.items()}
om = {k: v.most_common(1)[0][0] for k, v in obj.items()}
vm = {k: v.most_common(1)[0][0] for k, v in verb.items()}
TENSE = {'um': 'present', 'ak': 'past', 'es': 'future'}
out = []
for q in queries:
    ws = q.split()
    vw = [w for w in ws if not (w.startswith('qu') or w.startswith('za'))]
    if len(vw) != 1: vw = [w for w in ws if w[-2:] in TENSE]
    v = vw[0]; t = TENSE[v[-2:]]
    sw = [w for w in ws if w.startswith('qu')][0]; ow = [w for w in ws if w.startswith('za')][0]
    sn = 'one' if sw.endswith('il') else 'many'; on = 'one' if ow.endswith('il') else 'many'
    ss = sw[2:-2]; os_ = ow[2:-2]; vs = v[:-2]
    sN = sm.get(ss) or om.get(ss); oN = om.get(os_) or sm.get(os_); vv = vm.get(vs)
    if sN is None or oN is None or vv is None:
        print('MISS', q, ss, os_, vs); out.append('?')
    else:
        out.append(f"{sN}-{sn}-{vv}-{oN}-{on}-{t}")
ans0 = '|'.join(out)
print('ans0:', ans0[:150], '... missing', out.count('?'))

# ---------- record 1: Overlapping Export ----------
ob = json.loads(cs[1][1]['observations.json'])
recs = ob['records']; indices = ob['indices']; sha = ob['answer_sha256']
L = 101
print('nrecs', len(recs), 'nidx', len(indices), 'idx sample', indices[:5])
def try_conv(conv):
    src = [None]*L
    for start, rot, vals in recs:
        if conv == 'A':  # original[i] = vals[(i+rot)%16]
            fr = [vals[(i+rot) % 16] for i in range(16)]
        elif conv == 'B':
            fr = [vals[(i-rot) % 16] for i in range(16)]
        elif conv == 'C':  # left rotate stored by rot: original[i]=vals[(i-rot)%16] ... same as B
            fr = [vals[(i+rot) % 16] for i in range(16)]
        for i in range(16):
            p = (start + i) % L
            if src[p] is not None and src[p] != fr[i]: return None
            src[p] = fr[i]
    return src
for conv in ['A', 'B']:
    src = try_conv(conv)
    if src is None: print('conv', conv, 'inconsistent'); continue
    nknown = sum(1 for x in src if x is not None)
    print('conv', conv, 'consistent, known', nknown)
    if all(src[i] is not None for i in indices):
        ans = ','.join(str(src[i]) for i in indices)
        print(' ans candidate:', ans[:100], 'sha ok', hashlib.sha256(ans.encode()).hexdigest() == sha)
        if hashlib.sha256(ans.encode()).hexdigest() == sha:
            ans1 = ans
if 'ans1' in dir():
    state['10'] = [ans0, ans1]
    json.dump(state, open('/home/thinh/ctf/bypassctf/scratch/31/state.json', 'w'))
    try:
        c2 = lib.parse(lib.decrypt(byseq, 11, '\n'.join(state['10']).encode(), b'BA'))
        print('SEQ11 DECRYPT OK:', c2[0][0]['record'], '|', c2[1][0]['record'])
    except Exception as e:
        print('seq11 FAIL', repr(e))
