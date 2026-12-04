import fitz
import re
import os

BASE = 'D:/Master Exers/Deep Learning/docs/References/Papers'
p = os.path.join(BASE, 'Li2026_ConvNeXt_SwinTiny_DiabeticRetinopathy_FrontiersAI.pdf')
doc = fitz.open(p)
txt = '\n'.join(pg.get_text() for pg in doc)
doc.close()
txt = re.sub(r'[ \t]+', ' ', txt)

print('##### ABSTRACT/INTRO')
print(re.sub(r'\s+', ' ', txt[:2500]))

for kw in ['ablation', 'macro', 'seed', 'stage', 'concatenat', 'cross-validation', 'split', 'dataset comprises', 'images']:
    print('\n##### KW:', kw)
    for m in list(re.finditer(kw, txt, re.I))[:4]:
        s = max(0, m.start() - 350)
        print('  ...', re.sub(r'\s+', ' ', txt[s:m.start() + 450]).strip()[:700])
        print('  ---')
