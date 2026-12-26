import json
from pathlib import Path

# Đọc outputs từ 6 notebooks MAD
notebooks = {
    1: Path("logs/backup/01_MAD_1.ipynb"),
    2: Path("logs/backup/01_MAD_2.ipynb"),
    3: Path("logs/backup/01_MAD_3.ipynb"),
    4: Path("logs/backup/01_MAD_4.ipynb"),
    5: Path("logs/backup/01_MAD_5.ipynb"),
    6: Path("logs/backup/01_MAD_6.ipynb"),
}

results = {}

for mad_val, nb_path in notebooks.items():
    try:
        with open(nb_path, encoding='utf-8') as f:
            nb = json.load(f)
        
        # Tìm cell output có "Số cụm bệnh nhân/nhóm độc lập"
        for cell in nb.get('cells', []):
            if cell.get('cell_type') == 'code':
                outputs = cell.get('outputs', [])
                for output in outputs:
                    if output.get('name') == 'stdout':
                        text = ''.join(output.get('text', []))
                        if 'Số cụm bệnh nhân/nhóm độc lập:' in text:
                            # Extract number
                            import re
                            match = re.search(r'Số cụm bệnh nhân/nhóm độc lập:\s*(\d+)', text)
                            if match:
                                n_clusters = int(match.group(1))
                                results[mad_val] = n_clusters
                                print(f"MAD={mad_val}: {n_clusters} cụm")
                                break
    except Exception as e:
        print(f"MAD={mad_val}: Lỗi đọc - {e}")

print("\n=== TỔNG KẾT ===")
for mad_val in sorted(results.keys()):
    print(f"MAD < {mad_val}: {results[mad_val]} cụm")

