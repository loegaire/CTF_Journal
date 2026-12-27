A="23456789CFGHJMPQRVWX"
def decode(code):
    code=code.replace(' ','').replace('+','').upper()
    # take 10 chars (pad if shorter)
    # full code without '+': first 4 encode lat.. need city part; use prefix '7FG' region? Standard: OLC with short code needs reference
    pass

# Use the google plus code 'short' with reference city: implement full decode with prefix from reference point of Cuttack (~20.47, 85.88).
import math
def olc_decode_full(code):
    # code of full length (8 + 2 + optional) e.g. '7MGQ...'
    pass

# simpler: implement OLC encode/decode using known ref, and decode short codes relative to ref
def encode(lat, lon, length=10):
    lat=min(max(lat,-90),90); lon=((lon+180)%360)-180
    lat+=90; lon+=180
    res=[]
    lat_rem=lat; lon_rem=lon
    # pair encoding
    for i in range(length//2):
        base=20 if i==0 else 20   # actually first pair base 20, then 20?
        pass
    return None
# Let's do standard OLC:
PAIRS=[[20,20,20,20,20]]  # not needed
def olc_encode(lat, lon, length=10):
    latv=lat+90.0; lonv=lon+180.0
    out=""
    # first pair uses base 20 with alphabet length 20
    lat_res=400.0; lon_res=400.0
    i=0
    while len(out)<length:
        if i==0:
            base_lat=20.0; base_lon=20.0
            lat_res=400.0/20; lon_res=400.0/20
        elif i==1:
            lat_res=20.0/20; lon_res=20.0/20
        elif i==2:
            lat_res=1.0/20; lon_res=1.0/20
        elif i==3:
            lat_res=0.05/20; lon_res=0.05/20
        elif i>=4:
            lat_res=0.0025/20; lon_res=0.0025/20
        d_lat=int(latv/lat_res); latv-=d_lat*lat_res
        d_lon=int(lonv/lon_res); lonv-=d_lon*lon_res
        out+=A[d_lat]+A[d_lon]
        i+=1
    out=out[:8]+'+'+out[8:]
    return out

def olc_decode(code):
    code=code.strip().upper().replace(' ','')
    # strip after first 8 chars if plus present
    if '+' in code:
        body=code.replace('+','')
        body=body[:8]  # work on 8 chars
    else:
        body=code[:8]
    lat=-90.0; lon=-180.0
    lat_res=400.0; lon_res=400.0
    for pair in range(4):
        lat_res/=20; lon_res/=20
        d_lat=A.index(body[pair*2]); d_lon=A.index(body[pair*2+1])
        lat+=d_lat*lat_res; lon+=d_lon*lon_res
    return lat,lon

for c in ['FVHV+4V','FVGV+QCR','FVCV+P5','FVJ9+9C','FVM8+R37','FVG7+V2']:
    # short code: need to prepend region: solve by brute: try prefix from reference point (20.478,85.895) 6-char code? Actually short code format is 'XXYY+ZZ' with omitted leading 4 chars; we combine with reference point's first 4 chars.
    pass

ref=(20.4779,85.8947)
full=olc_encode(ref[0], ref[1], 10)
print('ref full code:', full)
prefix=full[:4]
print('prefix', prefix)
def short_to_full(sc, prefix4):
    sc=sc.replace(' ','')
    body=sc.replace('+','')
    # body is 6 chars: 4 from locality + 2
    return prefix4 + body[:4] + '+' + body[4:6] if len(body)==6 else None
# Actually 'FVHV+4V' -> chars 'FVHV' + '4V' = 6; full code = prefix4 + 'FVHV' + '4V' = 10 chars
def decode_short(sc, prefix4):
    body=sc.replace('+','')
    return olc_decode(prefix4 + body + '00'[:0])

for name,sc in [('BOSE','FVHV+4V'),('HOSTEL','FVGV+QCR'),('SCB','FVCV+P5'),('Stadium','FVJ9+9C'),('Fort','FVM8+R37'),('Chandi','FVG7+V2')]:
    body=sc.replace('+','').replace(' ','')
    fullcode=prefix+body  # 4+6=10
    lat,lon=olc_decode(fullcode)
    # center of cell
    d=((lat-ref[0])**2+(lon-ref[1])**2)**0.5
    # approx meters: 1 deg lat=111km, lon=104km at this lat
    dy=(lat-ref[0])*111000; dx=(lon-ref[1])*111000*math.cos(math.radians(20.48))
    print(f"{name:8s} {sc:10s} -> ({lat:.5f},{lon:.5f}) dist≈{ (dx*dx+dy*dy)**0.5:.0f} m (dx={dx:.0f},dy={dy:.0f})")
