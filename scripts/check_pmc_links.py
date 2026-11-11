import urllib.request
import re

url = 'https://www.ncbi.nlm.nih.gov/pmc/tools/openftlist/'
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        text = resp.read().decode()
        for m in re.finditer(r'<a\s+[^>]*href=[\"\']([^\"\']+)[\"\'][^>]*>(.*?)</a>', text, re.I):
            href, anchor = m.group(1), m.group(2)
            if 'file' in href.lower() or 'oa' in href.lower() or 'ftp' in href.lower():
                print(f"{anchor.strip()}: {href}")
except Exception as e:
    print(e)
