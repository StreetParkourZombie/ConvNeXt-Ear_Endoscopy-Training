import urllib.request
import json
import hashlib
import os
import time

OUT = 'D:/Master Exers/Deep Learning/docs/References/Papers'
MAIL = 'nguyentran20051807@gmail.com'

def fetch(url, referer=None, timeout=45):
    h = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
         'Accept': 'application/pdf,text/html;q=0.9,*/*;q=0.8'}
    if referer:
        h['Referer'] = referer
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def save(fname, url, referer=None):
    path = os.path.join(OUT, fname)
    try:
        data = fetch(url, referer)
    except Exception as e:
        print(f'  FAIL {fname}: {e}')
        return None
    if data[:4] != b'%PDF':
        print(f'  NOT-PDF {fname} (len={len(data)})')
        return None
    with open(path, 'wb') as f:
        f.write(data)
    print(f'  OK {fname}: {len(data)} bytes sha256={hashlib.sha256(data).hexdigest()[:16]}')
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

def unpaywall(doi):
    try:
        req = urllib.request.Request(f'https://api.unpaywall.org/v2/{doi}?email={MAIL}',
                                     headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=25) as r:
            return json.loads(r.read().decode())
    except Exception as e:
        print('  unpaywall err', e); return {}

CANDS = [
    ('Hasan2025_SAFF_ConvNeXt_KidneyDisease_IEEEAccess.pdf', '10.1109/access.2025.3634972'),
    ('Akter2025_CBAM_ConvNeXt_BrainTumour_IETImageProcessing.pdf', '10.1049/ipr2.70251'),
    ('Li2026_ConvNeXt_SwinTiny_DiabeticRetinopathy_FrontiersAI.pdf', '10.3389/frai.2026.1812599'),
    ('Wang2026_MultiEncoder_ConvNeXt_SmoothAttentionalFusion_Neurocomputing.pdf', '10.1016/j.neucom.2026.133533'),
    ('Zhang2026_FeatureFusion_Attention_ConvNeXt_ACM_BCB.pdf', '10.1145/3820664.3820701'),
]

res = {}
for fname, doi in CANDS:
    print('===', fname, '|', doi)
    d = unpaywall(doi)
    cands = []
    bl = d.get('best_oa_location') or {}
    if bl.get('url_for_pdf'):
        cands.append((bl['url_for_pdf'], bl.get('url')))
    for loc in d.get('oa_locations', []):
        if loc.get('url_for_pdf'):
            cands.append((loc['url_for_pdf'], loc.get('url')))
    print('  candidates:', len(cands))
    got = None
    for pdf_url, page in cands[:5]:
        got = save(fname, pdf_url, referer=page)
        if got:
            break
        time.sleep(2)
    res[fname] = {'doi': doi, 'pdf': got, 'candidates': [c[0] for c in cands]}

# also grab arXiv preprint of Neurocomputing paper
try:
    save('Wang2026_MultiEncoder_ConvNeXt_SmoothAttentionalFusion_ArXiv.pdf',
         'https://arxiv.org/pdf/2602.10137')
except Exception as e:
    print('arxiv fail', e)

with open(os.path.join(OUT, '_oa_download_log2.json'), 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=2, ensure_ascii=False)
print('done')
