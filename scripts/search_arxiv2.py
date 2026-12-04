import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

NS = {'a': 'http://www.w3.org/2005/Atom'}
ARX = '{http://arxiv.org/schemas/atom}'

QUERIES = [
    'all:"seed" AND all:"medical image classification" AND all:"reproducibility"',
    'all:"variance" AND all:"random seed" AND all:"deep learning" AND all:"evaluation"',
    'all:"confusion matrix" AND all:"error analysis" AND all:"medical imaging" AND all:"deep learning"',
    'all:"inference latency" AND all:"medical" AND all:"deep learning" AND all:"deployment"',
    'all:"feature pyramid" AND all:"medical image" AND all:"classification"',
    'all:"early" AND all:"features" AND all:"deep" AND all:"transfer learning" AND all:"fine-grained"',
]

def arxiv(query, max_results=8):
    url = f'http://export.arxiv.org/api/query?search_query={urllib.parse.quote(query)}&start=0&max_results={max_results}&sortBy=relevance'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (research audit)'})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            root = ET.fromstring(resp.read())
    except Exception as e:
        print(f'  !! {e}\n')
        return
    entries = root.findall('a:entry', NS)
    print(f'### {query} -> {len(entries)}')
    for e in entries:
        title = ' '.join(e.find('a:title', NS).text.split())
        link = e.find('a:id', NS).text
        pub = e.find('a:published', NS).text[:10]
        doi_el = e.find(ARX + 'doi')
        doi = doi_el.text if doi_el is not None else ''
        cm = e.find(ARX + 'comment')
        cm_txt = (cm.text.replace('\n', ' ')[:100] if cm is not None else '')
        print(f'  - {title}')
        print(f'    {link} | {pub} | DOI={doi} | {cm_txt}')
    print()

for q in QUERIES:
    arxiv(q)
