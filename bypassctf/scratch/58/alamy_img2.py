import re
txt=open('alamy_image_page.txt',encoding='utf-8').read()
h=open('alamy_image_page.html',encoding='utf-8',errors='replace').read()
print('TXT len',len(txt))
for kw in ('Photographer','photographer','Credit','Contributor','Date taken','Date Taken','Copyright','Licence','License','RM2JNFR54','2JNFR54','Brooklyn','Photographer:','Photographer/'):
    for m in list(re.finditer(kw, txt))[:3]:
        print('TXT',kw,'::',txt[max(0,m.start()-80):m.start()+200].replace('\n',' | ')[:280])
for kw in ('Photographer','photographer','Contributor','DateTaken','dateTaken','credit','Credit'):
    ms=list(re.finditer(kw,h))[:2]
    for m in ms:
        print('HTML',kw,'::',h[max(0,m.start()-100):m.start()+160].replace('\n',' ')[:260])
