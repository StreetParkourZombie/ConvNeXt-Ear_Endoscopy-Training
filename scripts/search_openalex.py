import urllib.request
import urllib.parse
import json

MAIL = 'nguyentran20051807@gmail.com'

def oa_search(query, per_page=12, extra_filter=''):
    url = (f'https://api.openalex.org/works?search={urllib.parse.quote(query)}'
           f'&per-page={per_page}&mailto={MAIL}{extra_filter}')
    req = urllib.request.Request(url, headers={'User-Agent': f'Mozilla/5.0 (mailto:{MAIL})'})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode())
    except Exception as e:
        print(f'  !! {e}')
        return
    print(f'### {query} {extra_filter} -> {data.get("meta",{}).get("count")}')
    for w in data.get('results', []):
        src = (w.get('primary_location') or {}).get('source') or {}
        loc = w.get('primary_location') or {}
        pdf = loc.get('pdf_url')
        print(f'  - {w.get("title")}')
        print(f'    {w.get("publication_year")} | {src.get("display_name")} | DOI={w.get("doi")} | cites={w.get("cited_by_count")}')
        if pdf:
            print(f'    PDF: {pdf}')
        oa = w.get('open_access') or {}
        if oa.get('oa_url'):
            print(f'    OA: {oa.get("oa_url")} ({oa.get("oa_status")})')
    print()

queries = [
    'ConvNeXt feature fusion image classification',
    'multi-stage feature fusion CNN classification ablation last stage',
    'hierarchical feature fusion ConvNeXt medical image',
    'feature pyramid fusion ConvNeXt classification',
]
for q in queries:
    oa_search(q)
