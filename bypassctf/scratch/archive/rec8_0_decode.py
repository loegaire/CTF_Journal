import json, zlib
d=json.load(open('scratch/archive/folio08.json'))
c=d['cryptograms'][0]; obs={o['name']:o['json'] for o in c['observations']}
li=obs['long-inscription.json']; symbols=obs['compound-lexicon.json']['symbols']
dic={'A':'wxa','B':'prz','C':'nfrh','D':'sp','E':'sw','F':'sbz','G':'bx','H':'drkg','J':'qwve','K':'azc','L':'ccp','M':'tu','N':'zv','P':'dpk','Q':'gb','R':'vu','S':'cjw','T':'mybz','U':'uzeq','V':'seqw','W':'zwx','X':'cu','Y':'qexj','Z':'frhg','2':'nbgx','3':'bbb','4':'rzef','5':'hjcu','6':'xbyc','7':'vrhq','8':'phrr','9':'db'}
# prefix-free check
codes=list(dic.values())
pf=[(a,b) for a in codes for b in codes if a!=b and b.startswith(a)]
print('prefix conflicts',pf)
enc2sym={v:k for k,v in dic.items()}
enc=li['encoded']; out=[]; i=0
while i<len(enc):
    found=None
    for L in (2,3,4):
        w=enc[i:i+L]
        if w in enc2sym: found=(w,enc2sym[w]); break
    if not found: print('FAIL at',i,enc[i:i+6]); break
    out.append(found[1]); i+=len(found[0])
msg=''.join(out)
print('decoded len',len(msg),'expected',li['symbol_count'],'msg',msg)
crc=zlib.crc32(msg.encode())&0xffffffff
print('crc msg',crc,'expected',li['crc32'],'match',crc==li['crc32'])
crc_enc=zlib.crc32(enc.encode())&0xffffffff
print('crc enc',crc_enc)
if len(msg)==li['symbol_count'] and crc==li['crc32']:
    ans=msg+'|'+','.join(dic[s] for s in symbols)
    print('ANSWER',ans)
    open('scratch/archive/rec8_0_answer.txt','w').write(ans)
