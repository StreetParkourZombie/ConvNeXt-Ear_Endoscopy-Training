import urllib.request

url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC6642402/pdf/main.pdf"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        print(html)
except Exception as e:
    print(e)
