import urllib.request
import re

url = "https://ir.ymlib.yonsei.ac.kr/handle/22282913/171095"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
try:
    with urllib.request.urlopen(req, timeout=20) as resp:
        html = resp.read().decode('utf-8', errors='ignore')
        print("Yonsei length:", len(html))
        # Look for bitstream or pdf link
        matches = re.findall(r'href=[\"\']([^\"\']+\.pdf[^\"\']*)[\"\']', html)
        print("Yonsei PDF links:", matches)
        matches2 = re.findall(r'href=[\"\'](/bitstream/[^\"\']+)[\"\']', html)
        print("Yonsei Bitstream links:", matches2)
except Exception as e:
    print("Yonsei err:", e)
