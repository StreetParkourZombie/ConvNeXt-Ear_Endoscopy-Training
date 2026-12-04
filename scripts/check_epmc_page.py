import urllib.request
import re

url = 'https://europepmc.org/article/PMC/PMC6642402'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req, timeout=10) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        print('EPMC html length:', len(html))
        for m in re.finditer(r'href=[\"\']([^\"\']+\.pdf[^\"\']*)[\"\']', html):
            print('PDF link:', m.group(1))
except Exception as e:
    print('Err:', e)
