import json
from pathlib import Path

# Extract cluster counts and model results from all 6 MAD notebooks
notebooks = [
    ('01_MAD_1.ipynb', 1),
    ('01_MAD_2.ipynb', 2),
    ('01_MAD_3.ipynb', 3),
    ('01_MAD_4.ipynb', 4),
    ('01_MAD_5.ipynb', 5),
    ('01_MAD_6.ipynb', 6),
]

results = {}

base_path = Path(r'd:\Master Exers\Deep Learning\logs\backup')

for notebook_name, mad_threshold in notebooks:
    nb_path = base_path / notebook_name
    
    with open(nb_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)
    
    mad_key = f'MAD<{mad_threshold}'
    results[mad_key] = {
        'threshold': mad_threshold,
        'clusters': None,
        'md5_duplicates': None,
        'near_duplicates': None,
        'models': {}
    }
    
    # Scan all cells for outputs
    for cell in nb['cells']:
        if cell['cell_type'] == 'code' and 'outputs' in cell:
            for output in cell['outputs']:
                if 'text' in output:
                    text = ''.join(output['text'])
                    
                    # Find cluster count
                    if 'Tổng số clusters:' in text or 'Tổng clusters:' in text:
                        for line in text.split('\n'):
                            if 'Tổng' in line and 'clusters' in line and 'clusters:' in line:
                                try:
                                    num = int(line.split('clusters:')[1].strip().split()[0])
                                    results[mad_key]['clusters'] = num
                                except:
                                    pass
                    
                    # Find MD5 duplicates
                    if 'MD5 duplicates:' in text or 'nhóm trùng MD5' in text:
                        for line in text.split('\n'):
                            if 'MD5' in line and ('nhóm' in line or 'duplicates' in line):
                                try:
                                    if 'nhóm' in line:
                                        num = int([w for w in line.split() if w.isdigit()][0])
                                    else:
                                        num = int(line.split(':')[1].strip().split()[0])
                                    results[mad_key]['md5_duplicates'] = num
                                except:
                                    pass
                    
                    # Find near-duplicates
                    if 'cặp gần trùng' in text or 'near-duplicate pairs' in text:
                        for line in text.split('\n'):
                            if 'cặp' in line or 'pairs' in line:
                                try:
                                    nums = [int(w) for w in line.split() if w.isdigit()]
                                    if nums:
                                        results[mad_key]['near_duplicates'] = nums[0]
                                except:
                                    pass
                    
                    # Find model results (accuracy, F1)
                    # Look for patterns like "Model A: Accuracy 90.44%" or "macro-F1: 0.9059"
                    for model_name in ['A', 'B', 'C', 'D', 'E']:
                        if f'Model {model_name}' in text or f'model_{model_name.lower()}' in text:
                            # Try to extract accuracy and F1
                            lines = text.split('\n')
                            for i, line in enumerate(lines):
                                if model_name in line:
                                    # Look in this line and next few lines
                                    search_text = '\n'.join(lines[i:min(i+10, len(lines))])
                                    
                                    if model_name not in results[mad_key]['models']:
                                        results[mad_key]['models'][model_name] = {}
                                    
                                    # Extract accuracy
                                    if 'Accuracy:' in search_text or 'accuracy:' in search_text:
                                        try:
                                            acc_line = [l for l in search_text.split('\n') if 'ccuracy' in l][0]
                                            acc_str = acc_line.split('ccuracy')[1].split(':')[1].strip()
                                            # Extract number before %
                                            acc_val = float(acc_str.split('%')[0].strip().replace(',', '.'))
                                            results[mad_key]['models'][model_name]['accuracy'] = acc_val
                                        except:
                                            pass
                                    
                                    # Extract F1
                                    if 'macro-F1:' in search_text or 'F1:' in search_text:
                                        try:
                                            f1_line = [l for l in search_text.split('\n') if 'F1' in l][0]
                                            f1_str = f1_line.split('F1')[1].split(':')[1].strip()
                                            f1_val = float(f1_str.split()[0].replace(',', '.'))
                                            results[mad_key]['models'][model_name]['f1'] = f1_val
                                        except:
                                            pass

# Print results
print("=" * 80)
print("EXTRACTED RESULTS FROM 6 MAD NOTEBOOKS")
print("=" * 80)

for mad_key in sorted(results.keys()):
    data = results[mad_key]
    print(f"\n{mad_key}:")
    print(f"  Clusters: {data['clusters']}")
    print(f"  MD5 duplicates: {data['md5_duplicates']}")
    print(f"  Near-duplicates: {data['near_duplicates']}")
    
    if data['models']:
        print(f"  Models:")
        for model, metrics in sorted(data['models'].items()):
            if metrics:
                acc = metrics.get('accuracy', 'N/A')
                f1 = metrics.get('f1', 'N/A')
                print(f"    {model}: Accuracy={acc}%, F1={f1}")

# Save to JSON
output_path = base_path / 'mad_results_summary.json'
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print(f"\n\nResults saved to: {output_path}")

