import urllib.request
import urllib.parse
import json
import time

MAIL = 'nguyentran20051807@gmail.com'

def src_by_issn(issn):
    url = f'https://api.openalex.org/sources?filter=issn:{issn}&mailto={MAIL}'
    req = urllib.request.Request(url, headers={'User-Agent': f'Mozilla/5.0 (mailto:{MAIL})'})
    for a in range(5):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                res = json.loads(r.read().decode())['results']
                if res:
                    d = res[0]
                    return {
                        'name': d.get('display_name'),
                        'publisher': d.get('host_organization_name'),
                        'h': d.get('summary_stats', {}).get('h_index'),
                        'citedness': d.get('summary_stats', {}).get('2yr_mean_citedness'),
                        'works': d.get('works_count'),
                        'topics': [t['display_name'] for t in d.get('topics', [])[:3]],
                    }
        except Exception as e:
            if a == 4:
                return {'error': str(e)}
            time.sleep(12)

VENUES = {
    '1043-7398': 'Journal of Visual Communication and Image Representation (JVCIR)',
    '2169-3536': 'IEEE Access',
    '1566-2535': 'Information Fusion',
    '0162-8828': 'Medical Image Analysis (control)',
    '1746-8094': 'Biomedical Signal Processing and Control (control)',
}

for issn, label in VENUES.items():
    d = src_by_issn(issn)
    print(f'{label}')
    print('   ', d)
    print()
    time.sleep(4)
