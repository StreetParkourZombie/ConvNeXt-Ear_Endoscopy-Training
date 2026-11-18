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
        print(f'  FAIL {fname}: {e}'); return None
    if data[:4] != b'%PDF':
        print(f'  NOT-PDF {fname} (len={len(data)})'); return None
    open(path, 'wb').write(data)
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
    ('MDPI2025_Hybrid_Learnable_Fusion_ConvNeXt_Swin_IoT.pdf', '10.3390/iot6020030'),
    ('MDPI2026_AEConvNeXt_Attention_Photovoltaic_Fault_AI.pdf', '10.3390/ai7060182'),
    ('Sensors2023_ConvNeXt_MultiPooling_ChannelAttention_ShipDetection.pdf', '10.3390/s23177641'),
    ('PeerJCS2025_HEMF_Hierarchical_MultiAttention_Fusion_Medical.pdf', '10.7717/peerj-cs.3181'),
    ('JAIC2026_ConvNeXt_TransferLearning_Canine_SkinDisease.pdf', '10.30871/jaic.v10i3.12792'),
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
        if got: break
        time.sleep(2)
    res[fname] = {'doi': doi, 'pdf': got}

with open(os.path.join(OUT, '_oa_download_log3.json'), 'w', encoding='utf-8') as f:
    json.dump(res, f, indent=2, ensure_ascii=False)
print('done')
