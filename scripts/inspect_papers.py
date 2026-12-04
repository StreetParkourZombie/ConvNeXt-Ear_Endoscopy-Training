import fitz
import os
import re

OUT = 'D:/Master Exers/Deep Learning/docs/References/Papers'
FILES = [
    'Luo2025_Improved_ConvNeXt_Tiny_Medical_Classification_ArXiv.pdf',
    'Chen2023_MultiScale_ConvNeXt_Fusion_Tampering_JVCIR_ArXiv.pdf',
    'MultiStage_Feature_Decorrelation_CNN_ArXiv.pdf',
    'SmallOrgan_Segmentation_Benchmarking_LimitedData_ArXiv.pdf',
    'BitIdentical_MedicalDL_Orthogonal_Init_ArXiv.pdf',
    'Efficient_SkinCancer_CNN_Accuracy_Tradeoff_ArXiv.pdf',
]

KEYS = re.compile(
    r'(baseline|ablation|stage\s*\d|concat|weighted fusion|multi-?level|multi-?scale|'
    r'feature pyramid|seed|latency|FLOPs|parameters|Macro|macro-F1|auc|'
    r'ConvNeXt-Tiny|ConvNeXt-T|dataset)', re.I)

for fn in FILES:
    path = os.path.join(OUT, fn)
    if not os.path.exists(path):
        print('MISSING', fn); continue
    doc = fitz.open(path)
    print('=' * 78)
    print(fn, '| pages:', len(doc), '| bytes:', os.path.getsize(path))
    full = '\n'.join(p.get_text() for p in doc)
    # abstract-ish: first 1200 chars of page1
    p1 = doc[0].get_text()
    print('--- HEAD ---')
    print(p1[:900].replace('\n', ' '))
    print('--- KEY HITS (max 14) ---')
    hits = []
    for m in KEYS.finditer(full):
        s = max(0, m.start() - 110)
        e = min(len(full), m.end() + 160)
        frag = ' '.join(full[s:e].split())
        if frag not in hits:
            hits.append(frag)
        if len(hits) >= 14:
            break
    for h in hits:
        print('  *', h)
    doc.close()
    print()
