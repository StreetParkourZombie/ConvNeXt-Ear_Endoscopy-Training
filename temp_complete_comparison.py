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
    
    # Get calibration data from calibration.json files
    js_cal_path = os.path.join(base_js, mad_str, 'g_42_local_jupyter_g', 'calibration.json')
    nonjs_cal_path = os.path.join(base_nonjs, mad_str, 'g_42_local_jupyter_g', 'calibration.json')
    
    js_ece_before = js_ece_after = js_temp = None
    nonjs_ece_before = nonjs_ece_after = nonjs_temp = None
    
    if os.path.exists(js_cal_path):
        try:
            with open(js_cal_path, 'r') as f:
                cal_data = json.load(f)
                js_ece_before = cal_data.get('ece_before')
                js_ece_after = cal_data.get('ece_after')
                js_temp = cal_data.get('gate_temperature')
        except Exception as e:
            print(f"Error reading JS calibration MAD {mad}: {e}")
    
    if os.path.exists(nonjs_cal_path):
        try:
            with open(nonjs_cal_path, 'r') as f:
                cal_data = json.load(f)
                nonjs_ece_before = cal_data.get('ece_before')
                nonjs_ece_after = cal_data.get('ece_after')
                nonjs_temp = cal_data.get('gate_temperature')
        except Exception as e:
            print(f"Error reading non-JS calibration MAD {mad}: {e}")
    
    results.append({
        'mad': mad,
        'js_accuracy': js_acc,
        'nonjs_accuracy': nonjs_acc,
        'js_ece_before': js_ece_before,
        'js_ece_after': js_ece_after,
        'js_temp': js_temp,
        'nonjs_ece_before': nonjs_ece_before,
        'nonjs_ece_after': nonjs_ece_after,
        'nonjs_temp': nonjs_temp
    })

print('MAD Threshold | JS Accuracy | Non-JS Accuracy | Δ Accuracy | JS ECE Before | JS ECE After | Non-JS ECE Before | Non-JS ECE After | JS Temp | Non-JS Temp')
print('------------------------------------------------------------------------------------------------------------------------------------------------------')

for r in results:
    delta = (r['nonjs_accuracy'] - r['js_accuracy']) if r['nonjs_accuracy'] and r['js_accuracy'] else None
    delta_str = f'{delta:.4f}' if delta is not None else 'N/A'
    
    print(f'MAD {r["mad"]:2} | '
          f'{r["js_accuracy"]:.4f if r["js_accuracy"] else "N/A":>12} | '
          f'{r["nonjs_accuracy"]:.4f if r["nonjs_accuracy"] else "N/A":>15} | '
          f'{delta_str:>11} | '
          f'{r["js_ece_before"]:.4f if r["js_ece_before"] else "N/A":>13} | '
          f'{r["js_ece_after"]:.4f if r["js_ece_after"] else "N/A":>11} | '
          f'{r["nonjs_ece_before"]:.4f if r["nonjs_ece_before"] else "N/A":>17} | '
          f'{r["nonjs_ece_after"]:.4f if r["nonjs_ece_after"] else "N/A":>15} | '
          f'{r["js_temp"]:.2f if r["js_temp"] else "N/A":>7} | '
          f'{r["nonjs_temp"]:.2f if r["nonjs_temp"] else "N/A":>9}')

# Summary statistics
js_accuracies = [r['js_accuracy'] for r in results if r['js_accuracy']]
nonjs_accuracies = [r['nonjs_accuracy'] for r in results if r['nonjs_accuracy']]

if js_accuracies:
    print(f'\nJS Accuracy Stats: Mean={sum(js_accuracies)/len(js_accuracies):.4f}, Min={min(js_accuracies):.4f}, Max={max(js_accuracies):.4f}')
if nonjs_accuracies:
    print(f'Non-JS Accuracy Stats: Mean={sum(nonjs_accuracies)/len(nonjs_accuracies):.4f}, Min={min(nonjs_accuracies):.4f}, Max={max(nonjs_accuracies):.4f}')

# Count wins
js_wins = sum(1 for r in results if r['js_accuracy'] and r['nonjs_accuracy'] and r['js_accuracy'] > r['nonjs_accuracy'])
nonjs_wins = sum(1 for r in results if r['js_accuracy'] and r['nonjs_accuracy'] and r['js_accuracy'] < r['nonjs_accuracy'])
ties = sum(1 for r in results if r['js_accuracy'] and r['nonjs_accuracy'] and r['js_accuracy'] == r['nonjs_accuracy'])

print(f'\nComparison: JS wins {js_wins}, Non-JS wins {nonjs_wins}, Ties {ties}')
