import urllib.request
import urllib.parse
import re

def search(query):
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
    try:
        with urllib.request.urlopen(req) as resp:
            data = resp.read().decode('utf-8', errors='ignore')
            matches = re.findall(r'result__snippet[^>]*>(.*?)</a>', data, re.DOTALL)
            print("=== Query:", query)
            for m in matches[:3]:
                clean = re.sub(r'<[^>]+>', '', m).strip()
                print("Snippet:", clean)
    except Exception as e:
        print("Error:", e)

search('site:scimagojr.com "Medical Image Analysis"')
search('site:scimagojr.com "Biomedical Signal Processing and Control"')
search('site:scimagojr.com "Annals of Biomedical Engineering"')
search('site:scimagojr.com "Medicine" "0025-7974"')
search('site:scimagojr.com "EBioMedicine"')
search('site:scimagojr.com "Neural Networks"')
search('site:scimagojr.com "Clinical and Experimental Otorhinolaryngology"')
search('portal.core.edu.au CVPR conference')
