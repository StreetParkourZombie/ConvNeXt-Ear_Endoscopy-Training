import urllib.request
import re

dois = {
    'Cha2019_Ensemble_Otoendoscopy_EBioMedicine.pdf': '10.1016/j.ebiom.2019.06.050',
    'Afify2024_Ear_Conditions_AnnBiomedEng.pdf': '10.1007/s10439-023-03422-8',
    'Guo2025_Otitis_Media_Classification_Medicine.pdf': '10.1097/MD.0000000000046218'
}

mirrors = ['https://sci-hub.se/', 'https://sci-hub.st/', 'https://sci-hub.ru/']

for filename, doi in dois.items():
    print(f"Checking {filename} ({doi})...")
    downloaded = False
    for m in mirrors:
        target_url = m + doi
        try:
            req = urllib.request.Request(target_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
            with urllib.request.urlopen(req, timeout=15) as resp:
                html = resp.read().decode('utf-8', errors='ignore')
                matches = re.findall(r'src=[\"\'](//[^\s\"\']+\.pdf|\bhttps?://[^\s\"\']+\.pdf)', html)
                if not matches:
                    matches = re.findall(r'href=[\"\'](//[^\s\"\']+\.pdf|\bhttps?://[^\s\"\']+\.pdf)', html)
                if matches:
                    pdf_url = matches[0]
                    if pdf_url.startswith('//'):
                        pdf_url = 'https:' + pdf_url
                    print(f"  Found PDF link: {pdf_url}")
                    pdf_req = urllib.request.Request(pdf_url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
                    with urllib.request.urlopen(pdf_req, timeout=30) as pdf_resp:
                        data = pdf_resp.read()
                        if data[:4] == b'%PDF':
                            out_path = f"D:/Master Exers/Deep Learning/docs/References/Papers/{filename}"
                            with open(out_path, 'wb') as f:
                                f.write(data)
                            print(f"  SUCCESS! Saved {filename} ({len(data)} bytes)")
                            downloaded = True
                            break
        except Exception as e:
            # print(f"  Mirror {m} err: {e}")
            pass
    if not downloaded:
        print(f"  FAILED to download {filename} from mirrors.")
