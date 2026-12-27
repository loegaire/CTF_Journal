import re
MORSE={'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.---':'J','-.-':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z','-----':'0','.----':'1','..---':'2','...--':'3','....-':'4','.....':'5','-....':'6','--...':'7','---..':'8','----.':'9','..--.-':'_','.-.-.-':'.','--..--':',','-.-.--':'!','..--..':'?','---...':':','-...-':'=','-....-':'-','-.--.':'/','-.--.-':')','-.--.':'('}

for line in open('scratch/s56_rle_out.txt'):
    if line.startswith('==='):
        print(line.strip()); continue
    runs=[(int(v),int(l)) for v,l in re.findall(r'(\d):(\d+)', line)]
    toks=[]; j=0
    while j < len(runs):
        v,l=runs[j]
        if v==2:
            sym='.' if l<120 else '-'
            k=j+1
            while k<len(runs) and runs[k][0]!=0: k+=1
            gap=runs[k][1] if k<len(runs) else 999
            toks.append((sym,gap)); j=k+1
        else: j+=1
    groups=[]; cur=[]
    for i,(sym,gap) in enumerate(toks):
        if sym=='S': continue
        cur.append(sym)
        if gap>=150:
            groups.append(''.join(cur)); cur=[]
    if cur: groups.append(''.join(cur))
    out=[]
    for g in groups:
        out.append(f"{MORSE.get(g,'['+g+']')}")
    print(" | ".join(f"{MORSE.get(g,'?'+g)}" for g in groups))
    print("RAW:", " ".join(groups))
