import hmac, hashlib, base64, sys
PAY='eyJ1aWQiOiI0NDA3OTNlYjYxMGM1YTFkMzk2NGQxNjUifQ'
SIG='b3vBbFDN0UZ8qVbG-mq3at9NrXTgZwselDHioP5yxCc'
SALT_CANDS=[b'itsdangerous', b'itsdangerous.Signer', b'lumora', b'lumora-session', b'lumora.session', b'lsid', b'session', b'lumora.signer', b'Lumora', b'flask-session']
def b64(b): return base64.urlsafe_b64encode(b).rstrip(b'=').decode()
def sigs_for(secret):
    if isinstance(secret,str): secret=secret.encode()
    out={}
    for salt in SALT_CANDS:
        # django-concat: key = sha256(salt + b"signer" + secret)
        key=hashlib.sha256(salt+b'signer'+secret).digest()
        out[f'dc:{salt.decode()}']=b64(hmac.new(key, PAY.encode(), hashlib.sha256).digest())
        # hmac: key = HMAC(secret, salt)
        key=hmac.new(secret, salt, hashlib.sha256).digest()
        out[f'hm:{salt.decode()}']=b64(hmac.new(key, PAY.encode(), hashlib.sha256).digest())
        # concat: key = salt + secret
        key=salt+secret
        out[f'cc:{salt.decode()}']=b64(hmac.new(key, PAY.encode(), hashlib.sha256).digest())
        # concat2: secret+salt
        key=secret+salt
        out[f'cs:{salt.decode()}']=b64(hmac.new(key, PAY.encode(), hashlib.sha256).digest())
    # none/no salt
    out['none']=b64(hmac.new(secret, PAY.encode(), hashlib.sha256).digest())
    # double hmac some frameworks do HMAC(secret, payload) directly? same as none
    return out
def check(secret):
    for name,s in sigs_for(secret).items():
        if hmac.compare_digest(s, SIG): return name
    return None
if __name__=='__main__':
    cands=['secret','lumora','lumora-secret','lumora_session','dev','dev-secret','changeme','supersecret','super-secret','password','admin','bypassctf','BYPASS_CTF','keep_digging','just_a_decoy_env_keep_digging','BYPASS_CTF{just_a_decoy_env_keep_digging}','lumora-market','lumora_market','lumora-marketplace','LumoraMarketplace']
    for c in cands:
        r=check(c)
        if r: print('FOUND',repr(c),r)
    print('curated done')
