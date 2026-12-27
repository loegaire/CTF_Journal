import json,re,subprocess,os
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/152.0.0.0 Safari/537.36"
cookie=open('dumps/cookie_header_auth.txt').read().strip()
# fetch challenges page to get csrf
html=subprocess.run(['curl','-sS','--max-time','30','-H',f'User-Agent: {UA}','-H',f'Cookie: {cookie}','https://bypassctf.isdf.tech/challenges'],capture_output=True,text=True).stdout
m=re.search(r"csrfNonce'?: ?\"([a-f0-9]+)\"",html)
nonce=m.group(1) if m else None
print('nonce',nonce)
def submit(cid,flag):
    body=json.dumps({'challenge_id':cid,'submission':flag})
    r=subprocess.run(['curl','-sS','--max-time','30','-X','POST','https://bypassctf.isdf.tech/api/v1/challenges/attempt','-H',f'User-Agent: {UA}','-H',f'Cookie: {cookie}','-H',f'CSRF-Token: {nonce}','-H','Content-Type: application/json','-d',body],capture_output=True,text=True)
    try: return json.loads(r.stdout)
    except: return {'raw':r.stdout[:200]}
flags={
 8:['bypass{f1c7d2bb1aa2a930fc7bf031}','BYPASS_CTF{f1c7d2bb1aa2a930fc7bf031}'],
 9:['bypass{f5b39799929fb13f268d5c13}','BYPASS_CTF{f5b39799929fb13f268d5c13}'],
 20:['BYPASS_CTF{dead_air_hymn_1d946854842a069aa56e4dec90da72fb}'],
 23:['BYPASS_CTF{hollow_automaton_02be89f94ee7acaa85671ca7c3b50e9f}'],
 26:['BYPASS_CTF{feral_circuit_73fbfc602356d5cc79253748c5511ec1}'],
 28:['BYPASS_CTF{cordyceps_census_d2cb6be32e9057854b43abc5ade69799}'],
 30:['BYPASS_CTF{7h3_57471c_l34rn3d_70_51n9}'],
 36:['BYPASS_CTF{7h3_pul53_r3fu53d_70_d13}'],
 42:['BYPASS_CTF{7h3_1mp05518l3_m4ch1n3_dr34m3d}'],
 46:['BYPASS_CTF{7h3_d00r5_cl053d_47_d4wn}'],
 49:['BYPASS_CTF{7h3_3mp7y_ch4nn3l_r3m41n5}'],
 51:['BYPASS_CTF{0n3_m0r3_h34r78347}'],
 53:['BYPASS_CTF{n0_0n3_15_ju57_4_num83r}'],
 55:['BYPASS_CTF{50m3wh3r3_83y0nd_7h3_w4ll}'],
 57:['BYPASS_CTF{18.607,73.875}'],
 62:['BYPASS_CTF{th3_c4m3r4_n3v3r_bl1nk3d}'],
 63:['BYPASS_CTF{IT_WAS_TURNING_GRILLE_CIPHER_007}'],
 66:['BYPASS_CTF{l457_5p00n_54v3d_c1v1l1z4710n}'],
 68:['BYPASS_CTF{7_eleven}','BYPASS_CTF{7-eleven}','BYPASS_CTF{7_11}'],
}
res={}
for cid,cands in flags.items():
    for f in cands:
        r=submit(cid,f)
        st=r.get('data',{}).get('status')
        print(cid,f,st,r.get('data',{}).get('message',''))
        if st=='correct':
            res[cid]=f; break
json.dump(res,open('dumps/verified_flags.json','w'),indent=2)
print('VERIFIED',len(res))
