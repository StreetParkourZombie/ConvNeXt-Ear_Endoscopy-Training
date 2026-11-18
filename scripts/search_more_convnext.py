import urllib.request
import urllib.parse
import json
import time

MAIL = 'nguyentran20051807@gmail.com'

def crossref(q, rows=10):
    url = (f'https://api.crossref.org/works?query.bibliographic={urllib.parse.quote(q)}'
           f'&rows={rows}&mailto={MAIL}&select=title,container-title,DOI,issued,type,author')
    req = urllib.request.Request(url, headers={'User-Agent': f'DL-audit (mailto:{MAIL})'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read().decode())['message']['items']
    except Exception as e:
        print('  !!', e); return []

def openalex(q, rows=8):
    url = (f'https://api.openalex.org/works?filter=title_and_abstract.search:{urllib.parse.quote(q)}'
           f'&per-page={rows}&mailto={MAIL}')
    req = urllib.request.Request(url, headers={'User-Agent': f'Mozilla/5.0 (mailto:{MAIL})'})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())['results']
        except Exception as e:
            print('  retry', e); time.sleep(10)
    return []

QS = [
    'ConvNeXt hierarchical feature fusion image classification',
    'ConvNeXt multi-level feature aggregation classification medical',
    'convnext pyramid feature fusion classification lightweight attention ablation',
    'convnext stages feature reuse classification transfer learning',
]

for q in QS:
    print('=' * 78)
    print('CROSSREF:', q)
    for it in crossref(q):
        ct = (it.get('container-title') or ['?'])[0]
        yr = (it.get('issued', {}).get('date-parts') or [[None]])[0][0]
        print(f'  - {(it.get("title") or ["?"])[0]}')
        print(f'    {ct} ({yr}) | {it.get("type")} | {it.get("DOI")}')
    time.sleep(2)

for q in ['ConvNeXt feature fusion classification', 'convnext stage feature aggregation']:
    print('=' * 78)
    print('OPENALEX:', q)
    for w in openalex(q):
        src = ((w.get('primary_location') or {}).get('source') or {})
        print(f'  - {w.get("title")}')
        print(f'    {w.get("publication_year")} | {src.get("display_name")} | {w.get("doi")} | cites={w.get("cited_by_count")}')
    time.sleep(3)
