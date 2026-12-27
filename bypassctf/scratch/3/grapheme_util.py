def graphemes(s):
    out=[]; i=0
    while i < len(s):
        j=i+1
        while j < len(s):
            c=s[j]
            if c in ('️','︎'):
                j+=1
            elif c=='‍':
                j+=1
                if j < len(s): j+=1
            else:
                break
        out.append(s[i:j]); i=j
    return out

def snap(text):
    return [{"char": g} for g in graphemes(text)]
