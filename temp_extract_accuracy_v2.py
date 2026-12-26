import json
import os
import re

# Paths
base_js = r'logs/backup/Others/model_g_before_regularization'
base_nonjs = r'logs/backup'

results = []

for mad in range(1, 7):
    mad_str = f'mad_{mad}'
    
    # JS run - get accuracy from evaluate_g.log (JSON format)
    js_eval_path = os.path.join(base_js, mad_str, '04_evaluate_g.log')
    js_acc = None
    if os.path.exists(js_eval_path):
        try:
            with open(js_eval_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                # Find JSON part
                json_start = content.find('{')
                json_end = content.rfind('}') + 1
                if json_start != -1 and json_end > json_start:
                    json_str = content[json_start:json_end]
                    data = json.loads(json_str)
                    js_acc = data.get('accuracy')
        except Exception as e:
            print(f"Error reading JS MAD {mad}: {e}")
    
    # Non-JS run - get accuracy from 05_compare_runs.log (tabular format)
    nonjs_compare_path = os.path.join(base_nonjs, mad_str, '05_compare_runs.log')
    nonjs_acc = None
    if os.path.exists(nonjs_compare_path):
        with open(nonjs_compare_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if 'g_42_local_jupyter_g' in line and 'G' in line:
                    # Parse tabular line
                    parts = line.strip().split()
                    # Accuracy is typically the 3rd numeric column after model name
                    # Look for a numeric value with decimal point
                    for i, part in enumerate(parts):
                        try:
                            if '.' in part and part.replace('.', '').isdigit():
                                # Found a number with decimal point
                                nonjs_acc = float(part)
                                break
                        except:
                            continue
                    break
    
    results.append({
        'mad': mad,
        'js_accuracy': js_acc,
        'nonjs_accuracy': nonjs_acc
    })

print('Accuracy extraction results:')
for r in results:
    print(f'MAD {r["mad"]}: JS={r["js_accuracy"]}, Non-JS={r["nonjs_accuracy"]}')
    
# Also extract calibration data from previous analysis
print('\nCalibration data from previous analysis:')
print('MAD Threshold | JS ECE Before | JS ECE After | Non-JS ECE Before | Non-JS ECE After | JS Temp | Non-JS Temp')
print('-----------------------------------------------------------------------------------------------------------')
