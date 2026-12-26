import json
import os
import re

# Paths
base_js = r'logs/backup/Others/model_g_before_regularization'
base_nonjs = r'logs/backup'

results = []

for mad in range(1, 7):
    mad_str = f'mad_{mad}'
    
    # JS run - get accuracy from evaluate_g.log
    js_eval_path = os.path.join(base_js, mad_str, '04_evaluate_g.log')
    js_acc = None
    if os.path.exists(js_eval_path):
        with open(js_eval_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if 'Overall Accuracy:' in line:
                    match = re.search(r'Overall Accuracy:\s*(\d+\.\d+)', line)
                    if match:
                        js_acc = float(match.group(1))
                        break
    
    # Non-JS run - get accuracy from 05_compare_runs.log
    nonjs_compare_path = os.path.join(base_nonjs, mad_str, '05_compare_runs.log')
    nonjs_acc = None
    if os.path.exists(nonjs_compare_path):
        with open(nonjs_compare_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if 'Overall Accuracy:' in line:
                    match = re.search(r'Overall Accuracy:\s*(\d+\.\d+)', line)
                    if match:
                        nonjs_acc = float(match.group(1))
                        break
    
    results.append({
        'mad': mad,
        'js_accuracy': js_acc,
        'nonjs_accuracy': nonjs_acc
    })

print('Accuracy extraction results:')
for r in results:
    print(f'MAD {r["mad"]}: JS={r["js_accuracy"]}, Non-JS={r["nonjs_accuracy"]}')
