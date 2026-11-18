import urllib.request
import urllib.parse
import json
import time
import xml.etree.ElementTree as ET

NS = {'a': 'http://www.w3.org/2005/Atom'}
ARX = '{http://arxiv.org/schemas/atom}'
MAIL = 'nguyentran20051807@gmail.com'

def arxiv(q, n=10):
    url = f'http://export.arxiv.org/api/query?search_query={urllib.parse.quote(q)}&start=0&max_results={n}&sortBy=relevance'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            root = ET.fromstring(r.read())
    except Exception as e:
        print('  !!', e); return
    for e in root.findall('a:entry', NS):
        t = ' '.join(e.find('a:title', NS).text.split())
        jr = e.find(ARX + 'journal_ref')
        doi = e.find(ARX + 'doi')
        print('  -', t)
        print('    ', e.find('a:id', NS).text.replace('http://', 'https://'),
              '|', e.find('a:published', NS).text[:10],
              '| DOI=', doi.text if doi is not None else '',
              '| JREF=', (jr.text[:70] if jr is not None else ''))

def crossref(q, rows=8):
    url = (f'https://api.crossref.org/works?query.bibliographic={urllib.parse.quote(q)}'
           f'&rows={rows}&mailto={MAIL}&select=title,container-title,DOI,issued,type')
    req = urllib.request.Request(url, headers={'User-Agent': f'DL-audit (mailto:{MAIL})'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            items = json.loads(r.read().decode())['message']['items']
    except Exception as e:
        print('  !!', e); return
    for it in items:
        ct = (it.get('container-title') or ['?'])[0]
        yr = (it.get('issued', {}).get('date-parts') or [[None]])[0][0]
        print('  -', (it.get('title') or ['?'])[0])
        print(f'    {ct} ({yr}) | {it.get("type")} | {it.get("DOI")}')

QUERIES = [
    'ti:"ConvNeXt" AND abs:"feature fusion" AND abs:"classification"',
    'abs:"multi-stage feature fusion" AND abs:"ConvNeXt"',
    'ti:"ConvNeXt" AND abs:"stage" AND abs:"attention" AND abs:"ablation"',
    'abs:"intermediate feature" AND abs:"ConvNeXt"',
]

for q in QUERIES:
    print('=' * 78)
    print('ARXIV:', q)
    arxiv(q)
    time.sleep(2)

CROSSREF_Q = [
    'ConvNeXt multi-stage feature fusion image classification',
    'ConvNeXt stage feature fusion medical image classification attention',
    'lightweight ConvNeXt Tiny medical image classification efficiency FLOPs',
]
for q in CROSSREF_Q:
    print('=' * 78)
    print('CROSSREF:', q)
    crossref(q)
    time.sleep(2)
