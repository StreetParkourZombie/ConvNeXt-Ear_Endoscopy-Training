import json, os, glob, sys

def read_calibration(path):
    with open(path, 'r') as f:
        return json.load(f)

# JS runs (model_g_before_regularization)
js_base = 'logs/backup/Others/model_g_before_regularization'
js_data = {}
for mad in range(1, 7):
    cal_path = f'{js_base}/mad_{mad}/g_42_local_jupyter_g/calibration.json'
    if os.path.exists(cal_path):
        js_data[mad] = read_calibration(cal_path)
        js_data[mad]['js_mode'] = js_data[mad].get('js_mode', 'js_as_feature')
    else:
        print(f'Missing JS calibration for mad_{mad}')

# Non-JS runs (regular mad_*)
nonjs_base = 'logs/backup'
nonjs_data = {}
for mad in range(1, 7):
    cal_path = f'{nonjs_base}/mad_{mad}/g_42_local_jupyter_g/calibration.json'
    if os.path.exists(cal_path):
        nonjs_data[mad] = read_calibration(cal_path)
        nonjs_data[mad]['js_mode'] = 'none'
    else:
        print(f'Missing non-JS calibration for mad_{mad}')

print('JS runs calibration summary:')
for mad in sorted(js_data.keys()):
    d = js_data[mad]
    print(f'  mad_{mad}: js_mode={d["js_mode"]}, ece_classifier_before={d["ece_classifier_before"]:.4f}, ece_classifier_after={d["ece_classifier_after"]:.4f}, classifier_temp={d["classifier_temperature"]:.4f}')

print()
print('Non-JS runs calibration summary:')
for mad in sorted(nonjs_data.keys()):
    d = nonjs_data[mad]
    ece_class_before = d.get('ece_classifier_before', d.get('ece_before'))
    ece_class_after = d.get('ece_classifier_after', d.get('ece_after'))
    gate_temp = d.get('gate_branch_temperature', 'N/A')
    print(f'  mad_{mad}: ece_classifier_before={ece_class_before:.4f}, ece_classifier_after={ece_class_after:.4f}, classifier_temp={d["classifier_temperature"]:.4f}, gate_temp={gate_temp}')
