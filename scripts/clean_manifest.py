import os
import json

OUT = r'D:\Master Exers\Deep Learning\docs\References\Papers'
M = os.path.join(OUT, '_manifest.json')

with open(M, encoding='utf-8') as f:
    d = json.load(f)

keep, dropped = [], []
for e in d:
    fn = e.get('file')
    if fn and (os.path.exists(os.path.join(OUT, fn)) or e.get('status') == 'metadata_only_no_pdf'):
        keep.append(e)
    else:
        dropped.append(fn)

with open(M, 'w', encoding='utf-8') as f:
    json.dump(keep, f, indent=2, ensure_ascii=False)

out = []
out.append(f'dropped stale: {dropped}')
out.append(f'kept {len(keep)}')
for e in keep:
    out.append(f"   {e['file']} | {e.get('status')}")
with open(r'D:\Master Exers\Deep Learning\runs\local_reports\_manifest_state.txt', 'w', encoding='utf-8') as f:
    f.write('\n'.join(out))
