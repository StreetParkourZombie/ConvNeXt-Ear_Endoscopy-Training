import urllib.request
import re

url = "https://pmc.ncbi.nlm.nih.gov/tools/openftlist/"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        text = resp.read().decode()
        for m in re.finditer(r'href=[\"\'](https://[^\"\']+)[\"\']', text):
            link = m.group(1)
            print(link)
except Exception as e:
    print(e)
