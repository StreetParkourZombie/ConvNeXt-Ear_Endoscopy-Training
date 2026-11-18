import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET

NS = {'a': 'http://www.w3.org/2005/Atom'}
ARX = '{http://arxiv.org/schemas/atom}'

for q in ['all:"multi-scale multi-dimensional MLP" AND all:"medical image"',
          'all:"Conv-SdMLPMixer"',
          'all:"multi-branch CNN" AND all:"MLP" AND all:"medical image classification"']:
    url = f'http://export.arxiv.org/api/query?search_query={urllib.parse.quote(q)}&start=0&max_results=6'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    print('###', q)
    try:
        with urllib.request.urlopen(req, timeout=25) as r:
            root = ET.fromstring(r.read())
        for e in root.findall('a:entry', NS):
            print('  -', ' '.join(e.find('a:title', NS).text.split()))
            print('    ', e.find('a:id', NS).text)
    except Exception as e:
        print('  !!', e)
    print()
