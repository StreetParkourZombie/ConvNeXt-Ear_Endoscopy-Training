import json
from pathlib import Path

notebooks = [
    ('01_MAD_1.ipynb', 1),
    ('01_MAD_2.ipynb', 2),
    ('01_MAD_3.ipynb', 3),
    ('01_MAD_4.ipynb', 4),
    ('01_MAD_5.ipynb', 5),
    ('01_MAD_6.ipynb', 6),
]

base_path = Path(r'd:\Master Exers\Deep Learning\logs\backup')

for nb_name, mad in notebooks:
    nb_path = base_path / nb_name
    
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    print(f"\n{'='*80}")
    print(f"{nb_name} (MAD < {mad})")
    print(f"{'='*80}")
    
    # Look for cells mentioning split or clusters
    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] == 'code' and 'outputs' in cell:
            for output in cell['outputs']:
                if 'text' in output:
                    text = ''.join(output['text'])
                    
                    # Look for final cluster count
                    if any(keyword in text.lower() for keyword in ['train:', 'val:', 'test:', 'split', 'cụm', 'nhóm độc lập']):
                        print(f"\nCell {i}:")
                        # Print relevant lines
                        for line in text.split('\n'):
                            if any(k in line.lower() for k in ['train', 'val', 'test', 'cụm', 'nhóm', 'clusters', 'tổng']):
                                print(f"  {line}")

