import re, urllib.request, urllib.parse
UA={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36'}
names=['algerian','jokerman','showcard gothic','snap itc','ravie','chiller','curlz mt','harrington','playbill','stencil','broadway','castellar','magneto','bauhaus 93','viner hand','matura','juice itc','blackadder','edwardian script','french script','papyrus','kristen itc','rockwell','copperplate','old english','felix titling','forty second street','gill sans ultra bold','eras bold','footlight','lucida blackletter','lucida calligraphy','lucida handwriting','mistral','monotype corsiva','onyx','parchment','tempus sans','vladimir script','wide latin','zapfino','desdemona','berlin sans','bookman','calisto','centaur','century gothic','perpetua','script mt bold','segoe script','bradley hand','brush script','freestyle script','harlow','kaufmann','kristen','magneto','nicole','ravie','shelley','tempus','rage italic','peignot','park avenue','balloon','candice','data seventy','pump','hobo','benguiat','bertram','bungee','choc','goudy stout','harrington','italia','kabal','kino','forte','colonna','georgia','arnold boecklin','bellevue','bickham','brophy','caslon','charlie','comic','corsiva','dorovar','engravers','gloucester','gothic','huxley','jenson','kabel','lithos','monotype','old town','palace','pretorian','quicksilver','rainbow','sceptre','tango','umbrella','victorian','westminster','xerox','youngbaron','zurich']
slugs=set()
for n in names:
    try:
        req=urllib.request.Request('https://fonts.cdnfonts.com/search?q='+urllib.parse.quote(n), headers=UA)
        h=urllib.request.urlopen(req, timeout=20).read().decode('utf-8','ignore')
        found=re.findall(r'href="/([a-z0-9-]+)\.font"', h)
        slugs |= set(found)
        print(n, len(found))
    except Exception as e:
        print('fail', n, e)
old=set(s.strip() for s in open('slugs.txt') if s.strip())
new=sorted(slugs-old)
print('new slugs', len(new))
open('slugs2.txt','w').write('\n'.join(new))
