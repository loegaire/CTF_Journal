import sqlite3,zlib,json,hashlib,sys
con=sqlite3.connect('artifacts/files/46_Quarantine_Ward_Six.sqlite')
con.row_factory=sqlite3.Row
COMMITS={r['id']:r['terminal'] for r in con.execute("select id,terminal from commits")}
rows=[dict(r) for r in con.execute("select * from patient")]
by_id={}
for r in rows:
    r['valid_crc']=(zlib.crc32(r['patch'].encode('utf-8'))==r['crc'])
    by_id.setdefault(r['id'],[]).append(r)

def sha_cells(cells):
    return hashlib.sha256(json.dumps(cells,separators=(',',':')).encode()).hexdigest()

final={}
chains={}
for cid,term in COMMITS.items():
    recs=by_id.get(cid,[])
    # index by after hash, only valid_crc maybe fallback
    end_recs=[r for r in recs if r['after']==term]
    # trace backwards via valid crc
    solutions=[]
    def dfs(cur_hash, chain, depth=0):
        if len(solutions)>10 or depth>50: return
        if cur_hash=='0'*64:
            solutions.append(list(reversed(chain)))
            return
        cands=[r for r in recs if r['after']==cur_hash and r['valid_crc']]
        for r in sorted(cands,key=lambda x:x['generation']):
            if r['generation']!=len(chain):  # generation should be depth from base? maybe
                pass
            dfs(r['before'], chain+[r], depth+1)
    dfs(term, [])
    if not solutions:
        # try without crc filter
        def dfs2(cur_hash, chain, depth=0):
            if len(solutions)>5 or depth>50: return
            if cur_hash=='0'*64:
                solutions.append(list(reversed(chain))); return
            for r in [r for r in recs if r['after']==cur_hash]:
                dfs2(r['before'], chain+[r], depth+1)
        dfs2(term, [])
        print(cid,"no valid-crc chain; fallback solutions",len(solutions))
    if not solutions:
        print(cid,"NO CHAIN"); continue
    # pick chain with all valid crc? compute cells forward
    good=[]
    for chain in solutions:
        cells=[0,0,0,0]
        ok=True
        for r in chain:
            p=json.loads(r['patch'])
            if p[0]=='base':
                cells=list(p[1])
            elif p[0]=='add':
                idx=p[1]; delta=p[2]
                if idx<0 or idx>=len(cells): ok=False; break
                cells[idx]+=delta
            else: ok=False; break
            if sha_cells(cells)!=r['after']: ok=False; break
        if ok:
            good.append((chain,cells))
    if not good:
        print(cid,"chain hash check failed",len(solutions)); continue
    # choose first good
    chain,cells=good[0]
    final[cid]=cells; chains[cid]=chain
    if len(good)>1:
        print(cid,"multiple good chains",len(good),"gens",[r['generation'] for r in chain])
    print(cid, "len",len(chain), "gens",[r['generation'] for r in chain], "final",cells)

print("reconstructed",len(final),"of",len(COMMITS))
# token candidates
pairs=[[cid, final[cid]] for cid in sorted(final)]
for name,obj in [
    ("pairs_compact", pairs),
    ("pairs_compact_spaces", pairs),
]:
    sep=(',',':') if 'compact' in name and 'spaces' not in name else None
    s=json.dumps(obj,separators=sep) if sep else json.dumps(obj)
    print(name, hashlib.sha256(s.encode()).hexdigest(), s[:120])
# maybe dict mapping
s=json.dumps(final,separators=(',',':'),sort_keys=True)
print("dict_compact",hashlib.sha256(s.encode()).hexdigest(),s[:120])
# maybe list of {"id":..., "cells":...}
s=json.dumps([{"id":k,"cells":v} for k,v in sorted(final.items())],separators=(',',':'))
print("objs_compact",hashlib.sha256(s.encode()).hexdigest(),s[:120])
# save
json.dump({"final":final,"chains":{k:[r['patch'] for r in v] for k,v in chains.items()}},open('dumps/46_chain.json','w'),indent=2)
