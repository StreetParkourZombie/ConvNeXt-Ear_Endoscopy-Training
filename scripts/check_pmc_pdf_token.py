import urllib.request
import re

url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC6642402/"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req) as resp:
        text = resp.read().decode('utf-8', errors='ignore')
        for m in re.finditer(r'pdf', text, re.I):
            start = max(0, m.start() - 30)
            end = min(len(text), m.end() + 50)
            print(text[start:end].replace('\n', ' '))
except Exception as e:
    print(e)
