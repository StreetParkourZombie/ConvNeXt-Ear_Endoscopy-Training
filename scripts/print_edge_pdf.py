import subprocess
import os
import time

edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
out_dir = r"D:\Master Exers\Deep Learning\docs\References\Papers"

urls = [
    ("Cha2019_Ensemble_Otoendoscopy_EBioMedicine.pdf", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6642402/"),
    ("Afify2024_Ear_Conditions_AnnBiomedEng.pdf", "https://pmc.ncbi.nlm.nih.gov/articles/PMC10940396/"),
    ("Guo2025_Otitis_Media_Classification_Medicine.pdf", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12662458/")
]

for filename, url in urls:
    pdf_out = os.path.join(out_dir, filename)
    cmd = [
        edge_path,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_out}",
        url
    ]
    print(f"Printing {url} to {filename}...")
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    print("Return code:", res.returncode)
    if os.path.exists(pdf_out):
        print(f"Generated {filename}: {os.path.getsize(pdf_out)} bytes")
    else:
        print(f"Failed to generate {filename}")
