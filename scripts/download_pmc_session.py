import urllib.request
import http.cookiejar

cookie_jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
    'Sec-Ch-Ua-Mobile': '?0',
    'Sec-Ch-Ua-Platform': '"Windows"',
    'Sec-Fetch-Dest': 'document',
    'Sec-Fetch-Mode': 'navigate',
    'Sec-Fetch-Site': 'same-origin',
    'Sec-Fetch-User': '?1',
    'Upgrade-Insecure-Requests': '1'
}

pmc_articles = {
    'Cha2019_Ensemble_Otoendoscopy_EBioMedicine.pdf': 'PMC6642402',
    'Afify2024_Ear_Conditions_AnnBiomedEng.pdf': 'PMC10940396',
    'Guo2025_Otitis_Media_Classification_Medicine.pdf': 'PMC12662458'
}

for filename, pmcid in pmc_articles.items():
    page_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
    pdf_url = f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/pdf/main.pdf"
    
    print(f"Fetching page {page_url}...")
    req_page = urllib.request.Request(page_url, headers=headers)
    try:
        resp_page = opener.open(req_page, timeout=20)
        print(f"  Page loaded ({len(resp_page.read())} bytes). Now requesting PDF...")
        
        pdf_headers = dict(headers)
        pdf_headers['Referer'] = page_url
        pdf_headers['Accept'] = 'application/pdf,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8'
        
        req_pdf = urllib.request.Request(pdf_url, headers=pdf_headers)
        resp_pdf = opener.open(req_pdf, timeout=30)
        data = resp_pdf.read()
        print(f"  Got response: {len(data)} bytes, Content-Type: {resp_pdf.headers.get('Content-Type')}")
        if data[:4] == b'%PDF':
            out_path = f"D:/Master Exers/Deep Learning/docs/References/Papers/{filename}"
            with open(out_path, 'wb') as f:
                f.write(data)
            print(f"  SUCCESS! Saved {filename} ({len(data)} bytes)\n")
        else:
            print(f"  Not PDF, starts with: {data[:100]}\n")
    except Exception as e:
        print(f"  Error: {e}\n")
