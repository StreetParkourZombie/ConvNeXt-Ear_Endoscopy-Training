import urllib.request
import urllib.parse
import json
import time

MAIL = 'nguyentran20051807@gmail.com'

def oa_search(query, per_page=10, filt=''):
    url = (f'https://api.openalex.org/works?search={urllib.parse.quote(query)}'
           f'&per-page={per_page}&mailto={MAIL}{filt}')
    req = urllib.request.Request(url, headers={'User-Agent': f'Mozilla/5.0 (mailto:{MAIL})'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode())
            break
        except Exception as e:
            if attempt == 3:
                print(f'  !! {e}')
                return
            time.sleep(8)
    print(f'### {query} -> {data.get("meta",{}).get("count")}')
    for w in data.get('results', []):
        src = (w.get('primary_location') or {}).get('source') or {}
        loc = w.get('primary_location') or {}
        print(f'  - {w.get("title")}')
        print(f'    {w.get("publication_year")} | {src.get("display_name")} | DOI={w.get("doi")} | cites={w.get("cited_by_count")}')
        if loc.get('pdf_url'):
            print(f'    PDF: {loc["pdf_url"]}')
        oa = w.get('open_access') or {}
        if oa.get('oa_url'):
            print(f'    OA: {oa.get("oa_url")} ({oa.get("oa_status")})')
    print()
    time.sleep(2)

for q in [
    'multi-scale ConvNeXt feature fusion localization',
    'feature pyramid fusion ConvNeXt brain age estimation',
    'random seed variance reproducibility deep learning medical imaging evaluation',
    'compute efficiency accuracy tradeoff deep learning medical image classification',
]:
    oa_search(q)
