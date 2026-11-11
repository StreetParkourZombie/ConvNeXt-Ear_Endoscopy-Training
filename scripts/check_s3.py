import urllib.request
import re

# National Institutes of Health NCBI Cloud / AWS open access datasets
# PMC Open Access subset is hosted on AWS S3!
# Let's check s3 bucket `pmc-oa-opendata`
# Documentation: https://www.ncbi.nlm.nih.gov/pmc/tools/openftlist/
# Registry of Open Data on AWS: s3://pmc-oa-opendata/

url = "https://pmc-oa-opendata.s3.amazonaws.com/oa_comm/xml/all/PMC6642402.xml"
req = urllib.request.Request(url, headers={'User-Agent': 'curl/7.88.1'})
try:
    with urllib.request.urlopen(req) as resp:
        print("S3 XML status:", resp.status)
except Exception as e:
    print("S3 XML err:", e)
