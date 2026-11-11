import urllib.request
import re

# PubMed Central provides an efetch or article web page that contains direct PDF links with specific session cookies or tokens
# Let's inspect PMC web page for PMC6642402
url = "https://pmc.ncbi.nlm.nih.gov/articles/PMC6642402/"
req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
})
try:
    with urllib.request.urlopen(req, timeout=15) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        print("PMC Page length:", len(html))
        # Look for pdf links
        pdf_links = re.findall(r'href=[\"\']([^\"\']+\.pdf[^\"\']*)[\"\']', html)
        print("PDF links found:", pdf_links)
except Exception as e:
    print("Err:", e)
