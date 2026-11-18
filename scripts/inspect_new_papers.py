import fitz
import glob
import os
import re

FILES = [
    'Wang2026_MultiEncoder_ConvNeXt_SmoothAttentionalFusion_Neurocomputing.pdf',
    'Li2026_ConvNeXt_SwinTiny_DiabeticRetinopathy_FrontiersAI.pdf',
    'Zhu2024_MultiScale_ConvNeXt_Fusion_Tampering_JVCIR.pdf',
    'Hao2023_ConvNeXt_ST_AFF_SkinDisease_IEEEAccess.pdf',
    'Zhu2023_MultiStage_Feature_Decorrelation_CNN_ArXiv.pdf',
    'Mamun2025_Efficient_SkinCancer_CNN_Accuracy_Tradeoff_ArXiv.pdf',
    'Shkolnikov2026_BitIdentical_MedicalDL_ArXiv.pdf',
]
BASE = 'D:/Master Exers/Deep Learning/docs/References/Papers'
KEYS = ['stage', 'fuse', 'fusion', 'ablation', 'FLOPs', 'parameter', 'seed', 'cross-validation', 'k-fold', 'macro', 'accuracy']

for f in FILES:
    p = os.path.join(BASE, f)
    if not os.path.exists(p):
        print('MISSING', f); continue
    doc = fitz.open(p)
    txt = '\n'.join(page.get_text() for page in doc)
    doc.close()
    print('=' * 78)
    print(f, '| chars', len(txt))
    print('--- HEAD ---')
    print(re.sub(r'\s+', ' ', txt[:900]))
    print('--- HITS ---')
    for k in KEYS:
        n = len(re.findall(k, txt, re.I))
        if n:
            print(f'   {k}: {n}')
    # find sentences containing key numbers
    for m in re.finditer(r'[^.]*?(?:FLOPs|parameters|latency|inference time)[^.]*\.', txt):
        s = re.sub(r'\s+', ' ', m.group(0)).strip()
        if len(s) < 400 and any(c.isdigit() for c in s):
            print('   *', s[:280])
    print()
