import urllib.request
import urllib.parse
import json

def get_openalex_metrics(issn_or_name):
    if issn_or_name.startswith('http') or '-' in issn_or_name:
        url = f"https://api.openalex.org/sources?filter=issn:{issn_or_name}"
    else:
        url = f"https://api.openalex.org/sources?search={urllib.parse.quote(issn_or_name)}"
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (mailto:nguyentran20051807@gmail.com)'})
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())['results'][0]
            print(f"Name: {data.get('display_name')}")
            print(f"Publisher: {data.get('host_organization_name')}")
            print(f"ISSN: {data.get('issn')}")
            print(f"H-index: {data.get('summary_stats', {}).get('h_index')}")
            print(f"2yr Citedness: {data.get('summary_stats', {}).get('2yr_mean_citedness')}")
            print(f"Works: {data.get('works_count')}")
            print("-" * 50)
    except Exception as e:
        print(f"Error {issn_or_name}: {e}")

sources = [
    '1361-8415', # Medical Image Analysis
    '0893-6080', # Neural Networks
    '2352-3964', # EBioMedicine
    '1746-8094', # Biomedical Signal Processing and Control
    '0090-6964', # Annals of Biomedical Engineering
    '1932-6203', # PLOS ONE
    '0025-7974', # Medicine
    '1976-8710', # Clinical and Experimental Otorhinolaryngology
]

for s in sources:
    get_openalex_metrics(s)
