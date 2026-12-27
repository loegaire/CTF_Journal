import sys, json, itertools, hashlib
sys.path.insert(0, '/home/thinh/ctf/bypassctf/scratch/16/tools')
import lib

def solve_column(ob, verbose=True):
    alpha = ob['alphabet']; probes = ob['probes']; target = ob['target']; length = ob['length']
    blocks = []
    for A, B in probes:
        assert len(A) == len(B) and len(A) % 7 == 0, (len(A), len(B))
        for k in range(0, len(A), 7): blocks.append((A[k:k+7], B[k:k+7]))
    if verbose: print('nblocks', len(blocks), 'len target', len(target), 'len%7', len(target) % 7)
    def consistent(pi):
        # B[j] = S(A[pi[j]])
        S = {}
        Sinv = {}
        for a, b in blocks:
            for j in range(7):
                x = a[pi[j]]; y = b[j]
                if x in S and S[x] != y: return None
                if y in Sinv and Sinv[y] != x: return None
                S[x] = y; Sinv[y] = x
        return S, Sinv
    sols = []
    for pi in itertools.permutations(range(7)):
        r = consistent(pi)
        if r: sols.append((pi, r[0], r[1]))
    if verbose: print('consistent perms', len(sols), [s[0] for s in sols[:5]])
    assert len(sols) == 1, len(sols)
    pi, S, Sinv = sols[0]
    # decode target: blocks of 7, pad? target length should be multiple of 7?
    t = target
    if len(t) % 7 != 0:
        # maybe pad? let's see
        pass
    out = []
    for k in range(0, len(t) - len(t) % 7, 7):
        b = t[k:k+7]
        a = ['']*7
        for j in range(7):
            a[pi[j]] = Sinv.get(b[j], '?')
        out.extend(a)
    msg = ''.join(out)
    if verbose: print('decoded', msg[:length+5])
    return pi, S, msg[:length], msg

if __name__ == '__main__':
    byseq = lib.load('/home/thinh/ctf/bypassctf/artifacts/16/Palimpsest_Index.img')
    state = json.load(open('/home/thinh/ctf/bypassctf/scratch/16/state.json'))
    DISPATCH = b'DISPATCH-DA1A39E06F54B507FA8DF85514F6775DDE6CC6230B467659'
    cs1 = lib.parse(lib.decrypt(byseq, 1, DISPATCH, b'PI'))
    ob1 = json.loads(cs1[1][1]['observations.json'])
    pi, S, msg1, full = solve_column(ob1)
    print('seq1 msg', msg1, 'MATCH', msg1 == state['1'][1], 'sha', hashlib.sha256(msg1.encode()).hexdigest() == ob1['answer_sha256'])
    cs57 = lib.parse(lib.decrypt(byseq, 57, '\n'.join(state['56']).encode(), b'PI'))
    ob57 = json.loads(cs57[1][1]['observations.json'])
    pi2, S2, msg57, full2 = solve_column(ob57)
    print('seq57 msg', msg57, 'sha', hashlib.sha256(msg57.encode()).hexdigest() == ob57['answer_sha256'])
    json.dump({'ans1': msg57}, open('/home/thinh/ctf/bypassctf/scratch/16/tools/column57.json', 'w'))
