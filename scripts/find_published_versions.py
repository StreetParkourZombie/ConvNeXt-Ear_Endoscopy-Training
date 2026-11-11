import urllib.request
import urllib.parse
import json
import time

MAIL = 'nguyentran20051807@gmail.com'

def oa_titles(titles):
    """Look up published versions by title via OpenAlex title search."""
    out = []
    for t in titles:
        url = (f'https://api.openalex.org/works?filter=title.search:{urllib.parse.quote(t)}'
               f'&per-page=5&mailto={MAIL}')
        req = urllib.request.Request(url, headers={'User-Agent': f'Mozilla/5.0 (mailto:{MAIL})'})
        data = None
        for a in range(4):
            try:
                with urllib.request.urlopen(req, timeout=25) as r:
                    data = json.loads(r.read().decode())
                break
            except Exception as e:
                if a == 3:
                    print('  !!', e)
                time.sleep(12)
        if not data:
            continue
        print('=' * 74)
        print('ARXIV TITLE:', t)
        for w in data.get('results', [])[:5]:
            src = (w.get('primary_location') or {}).get('source') or {}
            loc = w.get('primary_location') or {}
            oa = w.get('open_access') or {}
            print(f'  - {w.get("title")}')
            print(f'    {w.get("publication_year")} | {src.get("display_name")} | {w.get("doi")}')
            if loc.get('pdf_url'):
                print(f'    PDF: {loc["pdf_url"]}')
            if oa.get('oa_url'):
                print(f'    OA : {oa.get("oa_url")} ({oa.get("oa_status")})')
        time.sleep(5)
    return out

TITLES = [
    'An Efficient Medical Image Classification Method Based on a Lightweight Improved ConvNeXt-Tiny Architecture',
    'Multi-stage feature decorrelation constraints for improving CNN classification performance',
    'Challenges in Deep Learning-Based Small Organ Segmentation',
    'Optimizing Deep Learning for Skin Cancer Classification: A Computationally Efficient CNN with Minimal Accuracy Trade-Off',
    'Bit-Identical Medical Deep Learning via Structured Orthogonal Initialization',
]

oa_titles(TITLES)
