import json,time,urllib.error,urllib.parse,urllib.request
UA={'User-Agent':'research-script/1.0 (generic client)'}
def api(**k):
    k['format']='json'
    k['maxlag']=5
    for n in range(6):
        time.sleep(3)
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(k),headers=UA),timeout=40))
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(int(e.headers.get('Retry-After') or 20))
    raise SystemExit('begrensd')
r={}
def add(d):
    for p in d.get('query',{}).get('pages',{}).values():
        if 'imageinfo' in p: r[p['title']]=p['imageinfo'][0]
ip=dict(action='query',prop='imageinfo',iiprop='url|size',iiurlwidth=1600)
for q in ["Peperbus Bergen op Zoom","Gertrudiskerk Bergen op Zoom","Gertrudistoren Bergen op Zoom","Grote Kerk Bergen op Zoom toren","Bergen op Zoom kerktoren Grote Markt","Bergen op Zoom doorsnede toren","Bergen op Zoom opmeting kerk"]:
    add(api(generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=50,**ip))
todo=[x['title'] for q in ["Gertrudiskerk Bergen op Zoom","Peperbus Bergen op Zoom"] for x in api(action='query',list='search',srsearch=q,srnamespace=14,srlimit=20)['query']['search']]
print(todo)
for c in todo: add(api(generator='categorymembers',gcmtitle=c,gcmtype='file',gcmlimit=50,**ip))
json.dump(r,open(__import__('os').path.expanduser('~/Programming/peperbus/referentie/commons.json'),'w'),indent=1)
for t in sorted(r): print(t[5:],r[t]['width'],r[t]['height'])
