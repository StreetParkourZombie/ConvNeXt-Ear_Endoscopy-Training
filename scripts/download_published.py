import urllib.request
import json
import hashlib
import os
import time

OUT = 'D:/Master Exers/Deep Learning/docs/References/Papers'
MAIL = 'nguyentran20051807@gmail.com'

def get(url, referer=None, timeout=45):
    h = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
         'Accept': 'application/pdf,text/html;q=0.9,*/*;q=0.8'}
    if referer:
        h['Referer'] = referer
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.headers.get('Content-Type')

def save(fname, url, referer=None):
    path = os.path.join(OUT, fname)
    try:
        data, ct = get(url, referer)
    except Exception as e:
        print(f'  FAIL {fname}: {e}')
        return None
    if data[:4] != b'%PDF':
        print(f'  NOT-PDF {fname} (ct={ct}, len={len(data)})')
        return None
    with open(path, 'wb') as f:
        f.write(data)
    print(f'  OK {fname}: {len(data)} bytes sha256={hashlib.sha256(data).hexdigest()[:16]}')
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def oa_locs(doi):
    url = f'https://api.unpaywall.org/v2/{doi}?email={MAIL}'
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        print('  unpaywall err', e)
        return {}

CANDIDATES = [
    ('Hao2023_ConvNeXt_ST_AFF_SkinDisease_IEEEAccess.pdf', '10.1109/access.2023.3324042'),
    ('Ren2025_Conv_SdMLPMixer_InformationFusion.pdf', '10.1016/j.inffus.2025.102937'),
    ('Konrada2026_SmallOrgan_Benchmarking_LimitedData_BSPC.pdf', '10.1016/j.bspc.2026.111226'),
    ('Zhu2023_MultiScale_ConvNeXt_Fusion_Tampering_JVCIR.pdf', '10.1016/j.jvcir.2023.103981'),
]

results = {}
for fname, doi in CANDIDATES:
    print('===', fname, '|', doi)
    d = oa_locs(doi)
    cands = []
    bl = d.get('best_oa_location') or {}
    if bl.get('url_for_pdf'):
        cands.append((bl['url_for_pdf'], bl.get('url')))
    for loc in d.get('oa_locations', []):
        if loc.get('url_for_pdf'):
            cands.append((loc['url_for_pdf'], loc.get('url')))
    print('  candidates:', len(cands))
    got = None
    for pdf_url, page in cands[:6]:
        got = save(fname, pdf_url, referer=page)
        if got:
            break
        time.sleep(2)
    results[fname] = {'doi': doi, 'pdf': got, 'candidates': [c[0] for c in cands]}
    print()

with open(os.path.join(OUT, '_oa_download_log.json'), 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print('saved _oa_download_log.json')
