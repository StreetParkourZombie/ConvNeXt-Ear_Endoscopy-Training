import json
from pathlib import Path

nb_path = Path(r'd:\Master Exers\Deep Learning\logs\backup\01_MAD_1.ipynb')

with open(nb_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

print(f"Total cells: {len(nb['cells'])}")

# Find cells with cluster info
for i, cell in enumerate(nb['cells']):
    if cell['cell_type'] == 'code' and 'outputs' in cell and cell['outputs']:
        for output in cell['outputs']:
            if 'text' in output:
                text = ''.join(output['text'])
                if 'clusters' in text.lower() or 'tổng' in text.lower():
                    print(f"\n{'='*80}")
                    print(f"Cell {i} (found 'clusters' or 'tổng'):")
                    print(f"{'='*80}")
                    print(text[:1000])

