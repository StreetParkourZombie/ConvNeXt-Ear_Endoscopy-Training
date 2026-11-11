import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

NS = {'a': 'http://www.w3.org/2005/Atom'}

QUERIES = [
    'all:"ConvNeXt" AND all:"feature fusion"',
    'all:"ConvNeXt" AND all:"multi-level feature"',
    'all:"ConvNeXt" AND all:"feature aggregation"',
    'all:"ConvNeXt" AND all:"ablation"',
    'all:"multi-level feature fusion" AND cat:cs.CV AND all:"image classification"',
    'all:"staged feature" AND all:"CNN" AND all:"classification"',
]

def arxiv(query, max_results=12):
    url = f'http://export.arxiv.org/api/query?search_query={urllib.parse.quote(query)}&start=0&max_results={max_results}&sortBy=relevance'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (research literature audit)'})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            xml = resp.read()
    except Exception as e:
        print(f'  !! {e}')
        return
    root = ET.fromstring(xml)
    entries = root.findall('a:entry', NS)
    print(f'### {query}  -> {len(entries)} hits')
    for e in entries:
        title = ' '.join(e.find('a:title', NS).text.split())
        link = e.find('a:id', NS).text
        pub = e.find('a:published', NS).text[:10]
        doi_el = e.find('{http://arxiv.org/schemas/atom}doi')
        doi = doi_el.text if doi_el is not None else ''
        comment_el = e.find('{http://arxiv.org/schemas/atom}comment')
        comment = comment_el.text.replace('\n', ' ')[:90] if comment_el is not None else ''
        print(f'  - {title}')
        print(f'    {link} | {pub} | DOI={doi} | {comment}')
    print()

for q in QUERIES:
    arxiv(q)
