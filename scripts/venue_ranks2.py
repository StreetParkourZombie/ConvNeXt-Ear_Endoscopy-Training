import urllib.request
import urllib.parse
import json
import time

MAIL = 'nguyentran20051807@gmail.com'

def src_by_name(name):
    url = f'https://api.openalex.org/sources?search={urllib.parse.quote(name)}&mailto={MAIL}'
    req = urllib.request.Request(url, headers={'User-Agent': f'Mozilla/5.0 (mailto:{MAIL})'})
    for a in range(5):
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                res = json.loads(r.read().decode())['results']
                if res:
                    d = res[0]
                    return {
                        'name': d.get('display_name'),
                        'issn': d.get('issn'),
                        'publisher': d.get('host_organization_name'),
                        'h': d.get('summary_stats', {}).get('h_index'),
                        'citedness': d.get('summary_stats', {}).get('2yr_mean_citedness'),
                        'topics': [t['display_name'] for t in d.get('topics', [])[:3]],
                    }
        except Exception as e:
            if a == 4:
                return {'error': str(e)}
            time.sleep(12)

for n in ['Journal of Visual Communication and Image Representation',
          'Medical Image Analysis',
          'Information Fusion']:
    print(n)
    print('   ', src_by_name(n))
    print()
    time.sleep(4)
