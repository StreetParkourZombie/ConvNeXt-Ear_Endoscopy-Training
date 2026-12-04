import urllib.request
import urllib.parse
import json
import hashlib
import os
import time

MAIL = 'nguyentran20051807@gmail.com'
OUT = 'D:/Master Exers/Deep Learning/docs/References/Papers'

# arXiv id -> (filename, target published venue note)
TARGETS = [
    ('2508.11532', 'Luo2025_Improved_ConvNeXt_Tiny_Medical_Classification_ArXiv.pdf'),
    ('2208.13739', 'Chen2023_MultiScale_ConvNeXt_Fusion_Tampering_JVCIR_ArXiv.pdf'),
    ('2308.12880', 'MultiStage_Feature_Decorrelation_CNN_ArXiv.pdf'),
    ('2509.05892', 'SmallOrgan_Segmentation_Benchmarking_LimitedData_ArXiv.pdf'),
    ('2603.28040', 'BitIdentical_MedicalDL_Orthogonal_Init_ArXiv.pdf'),
    ('2505.21597', 'Efficient_SkinCancer_CNN_Accuracy_Tradeoff_ArXiv.pdf'),
]

def get_crossref(doi):
    url = f'https://api.crossref.org/works/{doi}'
    req = urllib.request.Request(url, headers={'User-Agent': f'DL-literature-audit (mailto:{MAIL})'})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                return json.loads(r.read().decode())['message']
        except Exception as e:
            if a == 2:
                return {'error': str(e)}
            time.sleep(5)

def arxiv_meta(aid):
    url = f'http://export.arxiv.org/api/query?id_list={aid}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    import xml.etree.ElementTree as ET
    NS = {'a': 'http://www.w3.org/2005/Atom'}
    ARX = '{http://arxiv.org/schemas/atom}'
    with urllib.request.urlopen(req, timeout=25) as r:
        root = ET.fromstring(r.read())
    e = root.find('a:entry', NS)
    title = ' '.join(e.find('a:title', NS).text.split())
    doi_el = e.find(ARX + 'doi')
    cm = e.find(ARX + 'comment')
    jr = e.find(ARX + 'journal_ref')
    return {
        'title': title,
        'doi': doi_el.text if doi_el is not None else '',
        'comment': cm.text.replace('\n', ' ').strip() if cm is not None else '',
        'journal_ref': jr.text if jr is not None else '',
    }

def download_pdf(aid, fname):
    url = f'https://arxiv.org/pdf/{aid}'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    if data[:4] != b'%PDF':
        return None
    path = os.path.join(OUT, fname)
    with open(path, 'wb') as f:
        f.write(data)
    return {'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}

results = []
for aid, fname in TARGETS:
    print('=' * 70)
    meta = arxiv_meta(aid)
    print('TITLE :', meta['title'])
    print('ARXIV DOI:', meta['doi'])
    print('COMMENT  :', meta['comment'][:160])
    print('JOURNAL  :', meta['journal_ref'])
    try:
        info = download_pdf(aid, fname)
        print('PDF     :', info)
    except Exception as e:
        info = None
        print('PDF ERR :', e)
    pub = {}
    if meta['doi']:
        cr = get_crossref(meta['doi'])
        if 'error' not in cr:
            src = (cr.get('container-title') or ['?'])[0]
            pub = {
                'venue': src,
                'published_doi': meta['doi'],
                'type': cr.get('type'),
                'year': (cr.get('issued', {}).get('date-parts') or [[None]])[0][0],
                'publisher': cr.get('publisher'),
                'volume': cr.get('volume'), 'page': cr.get('page'),
            }
            print('CROSSREF:', pub)
    results.append({'arxiv_id': aid, 'file': fname, 'arxiv': meta, 'published': pub, 'pdf': info})
    time.sleep(3)

with open(os.path.join(OUT, '_convnext_audit.json'), 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print('\nSaved _convnext_audit.json')
