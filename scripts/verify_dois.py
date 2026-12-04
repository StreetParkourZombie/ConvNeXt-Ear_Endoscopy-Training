import urllib.request
import urllib.parse
import json
import time

MAIL = 'nguyentran20051807@gmail.com'

def crossref_doi(doi):
    url = f'https://api.crossref.org/works/{doi}'
    req = urllib.request.Request(url, headers={'User-Agent': f'DL-audit (mailto:{MAIL})'})
    for a in range(3):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                return json.loads(r.read().decode())['message']
        except Exception as e:
            if a == 2:
                return {'error': str(e)}
            time.sleep(5)

DOIS = [
    '10.1016/j.jvcir.2023.103981',        # Effective image tampering localization multi-scale ConvNeXt fusion
    '10.1109/ACCESS.2023.3324042',        # ConvNeXt-ST-AFF skin disease
    '10.1016/j.inffus.2025.102937',       # Conv-SdMLPMixer Information Fusion
    '10.1016/j.bspc.2023.105534',         # HiFuse
    '10.1109/CVPR52688.2022.01167',       # ConvNeXt
    '10.1016/j.media.2017.07.005',        # Litjens
    '10.1016/j.meng.2025.105432',         # guess - Multi-branch CNN multi-scale fusion MLP
]

for doi in DOIS:
    m = crossref_doi(doi)
    if 'error' in m:
        print(f'--- {doi}\n    ERROR {m["error"]}\n')
        continue
    print('---', doi)
    print('    Title    :', (m.get('title') or ['?'])[0])
    print('    Venue    :', (m.get('container-title') or ['?'])[0], '|', m.get('publisher'))
    print('    Year/Type:', (m.get('issued', {}).get('date-parts') or [[None]])[0][0], '|', m.get('type'))
    print('    Vol/Page :', m.get('volume'), '/', m.get('page'))
    au = m.get('author', [])
    print('    Authors  :', ', '.join(f"{a.get('family','?')} {a.get('given','')}" for a in au[:4]), '...' if len(au) > 4 else '')
    print()
    time.sleep(2)
