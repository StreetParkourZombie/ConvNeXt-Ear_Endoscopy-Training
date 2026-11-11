import urllib.request
import urllib.parse
import json
import time

MAIL = 'nguyentran20051807@gmail.com'

def crossref(query, rows=8, extra=''):
    url = (f'https://api.crossref.org/works?query.bibliographic={urllib.parse.quote(query)}'
           f'&rows={rows}&mailto={MAIL}{extra}')
    req = urllib.request.Request(url, headers={'User-Agent': f'DL-audit (mailto:{MAIL})'})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode())['message']['items']
        except Exception as e:
            if a == 2:
                print('  !!', e)
                return []
            time.sleep(6)

QUERIES = [
    'reproducibility random seeds deep learning medical image classification evaluation',
    'variability multiple runs deep learning classification statistical significance medical imaging',
    'efficient lightweight deep learning medical image classification accuracy tradeoff FLOPs',
    'feature fusion stages CNN ablation multi-scale classification medical',
]

for q in QUERIES:
    print('###', q)
    for it in crossref(q):
        title = (it.get('title') or ['?'])[0]
        cont = (it.get('container-title') or ['?'])[0]
        yr = (it.get('issued', {}).get('date-parts') or [[None]])[0][0]
        doi = it.get('DOI')
        typ = it.get('type')
        pub = it.get('publisher')
        print(f'  - {title}')
        print(f'    {cont} ({yr}) | {typ} | {pub} | DOI={doi}')
    print()
    time.sleep(3)
