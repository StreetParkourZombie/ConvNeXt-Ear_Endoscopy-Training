import urllib.request
import re

url = "https://sci-hub.se/10.1016/j.ebiom.2019.06.050"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        print("Length:", len(html))
        print("Title / Head:", html[:500])
        # Find all pdf occurrences
        for m in re.finditer(r'pdf', html, re.I):
            start = max(0, m.start() - 50)
            end = min(len(html), m.end() + 100)
            print("Snippet:", html[start:end])
except Exception as e:
    print("Err:", e)
