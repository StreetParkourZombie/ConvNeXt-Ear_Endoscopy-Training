import urllib.request
import re
import json
import time

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

def search_issn(issn):
    url = f'https://www.scimagojr.com/journalsearch.php?q={issn}&tip=iss'
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            html = r.read().decode('utf-8', errors='ignore')
    except Exception as e:
        return {'error': str(e)}
    m = re.search(r'q=(\d+)&amp;tip=sid', html)
    sid = m.group(1) if m else None
    name = None
    mn = re.search(r'journalsearch\.php\?q=\d+&amp;tip=sid[^>]*>\s*<[^>]*>([^<]{3,120})</', html)
    if mn:
        name = ' '.join(mn.group(1).split())
    if not sid:
        return {'error': 'no sid', 'name': name}
    return {'name': name, 'sid': sid}

def fetch_sid(sid):
    url = f'https://www.scimagojr.com/journalsearch.php?q={sid}&tip=sid&clean=0'
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            html = r.read().decode('utf-8', errors='ignore')
    except Exception as e:
        return {'error': str(e)}
    txt = re.sub(r'<[^>]+>', ' ', html)
    txt = ' '.join(txt.split())
    def grab(pat):
        m = re.search(pat, txt)
        return m.group(1).strip() if m else None
    return {
        'title': grab(r'((?:[A-Z][^|]{5,90}))\s+United States\s+\|'),
        'sjr': grab(r'SJR 2025\s+([0-9.]+)'),
        'quartile': grab(r'SJR 2025\s+[0-9.]+\s+(Q[1-4])'),
        'hindex': grab(r'H-Index\s+(\d+)'),
        'issn': grab(r'ISSN\s+([0-9,\s]+?)\s+Coverage'),
        'publisher': grab(r'Publisher\s+([A-Za-z.\s,&]+?)\s+Discover more'),
    }

ISSN_LIST = ['0893-6080', '2352-3964', '0090-6964', '1932-6203', '0025-7974', '1976-8710']
out = {}
for issn in ISSN_LIST:
    s = search_issn(issn)
    print('SEARCH', issn, '->', s)
    if 'sid' in s:
        d = fetch_sid(s['sid'])
        print('   DETAIL:', d)
        out[issn] = {'search': s, 'detail': d}
    time.sleep(4)

with open('D:/Master Exers/Deep Learning/docs/References/Papers/_scimago_audit.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print('saved _scimago_audit.json')
