import sys
def parse_vcd(fn):
    # returns dict name -> list of (time_ns, value 0/1)
    names={}
    events={}
    t=0
    with open(fn) as f:
        in_defs=True
        for line in f:
            line=line.strip()
            if not line: continue
            if in_defs:
                if line.startswith('$var'):
                    p=line.split()
                    # $var wire 1 a ch0 $end
                    code=p[3]; name=p[4]
                    names[code]=name
                    events[name]=[]
                elif line.startswith('$enddefinitions'): in_defs=False
                continue
            if line.startswith('#'):
                t=int(line[1:]); continue
            if line.startswith('$'): continue
            if line[0] in '01xz':
                val=line[0]; code=line[1:]
                if code in names: events[names[code]].append((t,val))
            elif line[0] in 'bB':
                # vector, ignore
                pass
    return names,events
if __name__=='__main__':
    for fn in sys.argv[1:]:
        names,ev=parse_vcd(fn)
        print(fn, names)
        for nm in names.values():
            e=ev[nm]
            print(' ',nm,'transitions',len(e),'first',e[0] if e else None,'last',e[-1] if e else None)
