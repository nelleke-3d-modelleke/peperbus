import json,time,urllib.request,urllib.error,os,re
os.chdir(__import__('os').path.expanduser('~/Programming/peperbus/referentie'))
r=json.load(open('commons.json'))
pat=r"D\.van Stolk|Stolk\(1750|View NNW|aan de Grote Markt|zoom 061|2010 06|sideview|Gertrudiskerk\d|foto2|IMG 8306|foto4|zoom 00[47]|zoom gertrudiskerk|Gertrudiskerk( \d)?\.jpg|toren van de Sint|plein|9116|Aanzicht|Exterieur naar|oost gevel toren|Besteding"
def get(u,f):
    for n in range(5):
        time.sleep(2)
        try:
            d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-script/1.0 (generic client)'}),timeout=60).read(); open(f,'wb').write(d); return
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(20)
            else: print(e.code,u); return
for t,i in r.items():
    if re.search(pat,t) and t.lower().endswith('jpg'):
        f=re.sub(r'[^\w.-]+','_',t[5:])
        if not os.path.exists(f): get(i['url'] if 'Stolk' in t else i.get('thumburl') or i['url'],f)
os.makedirs('dbnl',exist_ok=True)
for n in range(11,33):
    f=f'dbnl/ill{n:04}.gif'
    if not os.path.exists(f): get(f'https://www.dbnl.org/tekst/_jaa030199101_01/_jaa030199101ill{n:04}.gif',f)
