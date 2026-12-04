import urllib.request
import json

# Let's search Semantic Scholar for Cha 2019
url = "https://api.semanticscholar.org/graph/v1/paper/10.1016/j.ebiom.2019.06.050?fields=title,openAccessPdf"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
        print("Semantic Scholar Cha:", data)
except Exception as e:
    print("Err:", e)
