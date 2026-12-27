import json, urllib.request, urllib.error, time
B="http://20.207.193.56:8800"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
lsid=[l.split('\t')[-1].strip() for l in open('/tmp/lum3.txt') if 'lsid' in l][0]
H={'Content-Type':'application/json','User-Agent':UA,'Cookie':'lsid='+lsid}
def post(payload):
    r=urllib.request.Request(B+'/api/seller/apply', data=json.dumps(payload).encode(), headers=H)
    try:
        with urllib.request.urlopen(r,timeout=20) as resp: return resp.read().decode()
    except urllib.error.HTTPError as e: return 'HTTP%d %s'%(e.code,e.read().decode()[:120])
    except Exception as e: return 'ERR '+str(e)
fields="uid email password password_hash passwd pass pw wallet credit credits balance role roles scope scopes staff is_staff admin is_admin seller is_seller activated activated_seller seller_activated is_activated_seller verified approved status tier permissions perms groups group flags token secret api_key key session sid store stores storeId store_id orders order order_history refunds bond bond_paid seller_bond application applications profile name display_name nickname bio avatar created_at id _id user_id account_id seller_id owner owner_uid user users userdata data config settings prefs preferences is_verified is_active account_type user_type kind type level access_level is_approved".split()
allowed=[]; denied=[]
for f in fields:
    body=post({"store":"SpiceRoute","profile":{"description":"x"}, f: "A"})
    if 'field not allowed' in body:
        denied.append((f,body[:60]))
    elif 'account is not yet an activated seller' in body:
        allowed.append(f)
    else:
        print('OTHER', f, body[:100], flush=True)
print('DENIED:', denied)
print('ALLOWED count', len(allowed), allowed)
