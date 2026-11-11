import urllib.request
import urllib.parse
import json
import time

MAIL = 'nguyentran20051807@gmail.com'

def s2(title):
    url = ('https://api.semanticscholar.org/graph/v1/paper/search?query='
           + urllib.parse.quote(title) + '&fields=title,venue,year,externalIds,openAccessPdf&limit=5')
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    for a in range(4):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            if a == 3:
                print('  !!', e)
                return {}
            time.sleep(10)

def crossref(title, rows=5):
    url = (f'https://api.crossref.org/works?query.bibliographic={urllib.parse.quote(title)}'
           f'&rows={rows}&mailto={MAIL}')
    req = urllib.request.Request(url, headers={'User-Agent': f'DL-audit (mailto:{MAIL})'})
    for a in range(4):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode())['message']['items']
        except Exception as e:
            if a == 3:
                print('  !!', e); return []
            time.sleep(10)

for t in ['Improved ConvNeXt-Tiny medical image classification dual global pooling feature fusion',
          'IConvNeXt-Tiny']:
    print('#' * 74)
    print('S2 for:', t)
    d = s2(t)
    for p in d.get('data', []):
        print(f'  - {p.get("title")}')
        print(f'    {p.get("venue")} ({p.get("year")}) | {p.get("externalIds")} | OA={p.get("openAccessPdf")}')
    print('CROSSREF for:', t)
    for it in crossref(t):
        print(f'  - {(it.get("title") or ["?"])[0]}')
        print(f'    {(it.get("container-title") or ["?"])[0]} ({(it.get("issued",{}).get("date-parts") or [[None]])[0][0]}) | DOI={it.get("DOI")}')
    print()
    time.sleep(5)
