import urllib.request
import urllib.parse
import json

# Fetch CORE ranking for CVPR
url = "https://api.crossref.org/works?query=Computer+Vision+and+Pattern+Recognition&rows=1"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
        print("Crossref OK")
except Exception as e:
    print("Err:", e)
