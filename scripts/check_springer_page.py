import urllib.request
import re

url = "https://link.springer.com/10.1007/s10439-023-03422-8"
req = urllib.request.Request(url, headers={'User-Agent': 'curl/8.0'})
try:
    with urllib.request.urlopen(req) as resp:
        print(resp.read().decode('utf-8', errors='ignore'))
except Exception as e:
    print(e)
