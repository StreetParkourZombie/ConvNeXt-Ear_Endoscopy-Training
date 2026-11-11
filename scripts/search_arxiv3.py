import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import time

NS = {'a': 'http://www.w3.org/2005/Atom'}
ARX = '{http://arxiv.org/schemas/atom}'

QUERIES = [
    'all:"data leakage" AND all:"medical image" AND all:"cross-validation"',
    'all:"augmentation" AND all:"leakage" AND all:"deep learning" AND all:"evaluation"',
    'all:"patient-level" AND all:"split" AND all:"medical imaging" AND all:"overfitting"',
    'all:"intermediate features" AND all:"transfer learning" AND all:"layers"',
    'all:"deep feature" AND all:"redundancy" AND all:"layers" AND all:"classification"',
]

for q in QUERIES:
    url = f'http://export.arxiv.org/api/query?search_query={urllib.parse.quote(q)}&start=0&max_results=8&sortBy=relevance'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    print('###', q)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            root = ET.fromstring(r.read())
    except Exception as e:
        print('  !!', e); continue
    for e in root.findall('a:entry', NS):
        title = ' '.join(e.find('a:title', NS).text.split())
        link = e.find('a:id', NS).text
        pub = e.find('a:published', NS).text[:10]
        doi_el = e.find(ARX + 'doi')
        cm = e.find(ARX + 'comment')
        jr = e.find(ARX + 'journal_ref')
        print('  -', title)
        print('    ', link, '|', pub, '| DOI=', doi_el.text if doi_el is not None else '')
        print('     journal_ref:', jr.text if jr is not None else '', '|', (cm.text.replace('\n',' ')[:80] if cm is not None else ''))
    print()
    time.sleep(2)
