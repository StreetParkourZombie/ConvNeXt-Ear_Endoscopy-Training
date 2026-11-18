import json
import hashlib
import os
import fitz

OUT = 'D:/Master Exers/Deep Learning/docs/References/Papers'
MANIFEST = os.path.join(OUT, '_manifest.json')

NEW = [
    {
        'file': 'Zhu2024_MultiScale_ConvNeXt_Fusion_Tampering_JVCIR.pdf',
        'title': 'Effective image tampering localization with multi-scale ConvNeXt feature fusion',
        'doi': '10.1016/j.jvcir.2023.103981',
        'venue': 'Journal of Visual Communication and Image Representation (Elsevier)',
        'quartile': 'Q2 (SCImago 2025: SJR 0.573, H-index 107)',
        'provenance': 'Publisher OA via Unpaywall (green arXiv accepted manuscript)',
        'rq': 'RQ1',
    },
    {
        'file': 'Hao2023_ConvNeXt_ST_AFF_SkinDisease_IEEEAccess.pdf',
        'title': 'ConvNeXt-ST-AFF: A Novel Skin Disease Classification Model Based on Fusion of ConvNeXt and Swin Transformer',
        'doi': '10.1109/access.2023.3324042',
        'venue': 'IEEE Access',
        'quartile': 'Q1 (SCImago 2025: SJR 0.884, H-index 338)',
        'provenance': 'IEEE gold OA PDF',
        'rq': 'RQ1',
    },
    {
        'file': 'Ren2025_Conv_SdMLPMixer_InformationFusion.pdf',
        'title': 'Conv-SdMLPMixer: A hybrid medical image classification network based on multi-branch CNN and multi-scale multi-dimensional MLP',
        'doi': '10.1016/j.inffus.2025.102937',
        'venue': 'Information Fusion (Elsevier)',
        'quartile': 'Q1 (SCImago 2025: SJR 4.197, H-index 201)',
        'provenance': 'Publisher version (no OA PDF located; metadata verified via Crossref)',
        'rq': 'RQ1',
        'pdf_missing': True,
    },
    {
        'file': 'Konrada2026_SmallOrgan_Benchmarking_LimitedData_BSPC.pdf',
        'title': 'Challenges in deep learning-based small organ segmentation: A benchmarking perspective for medical research with limited datasets',
        'doi': '10.1016/j.bspc.2026.111226',
        'venue': 'Biomedical Signal Processing and Control (Elsevier)',
        'quartile': 'Q1 (SCImago 2025: SJR 1.336, H-index 141)',
        'provenance': 'Publisher accepted version via Unpaywall',
        'rq': 'RQ2',
    },
    {
        'file': 'Zhu2023_MultiStage_Feature_Decorrelation_CNN_ArXiv.pdf',
        'title': 'Multi-stage feature decorrelation constraints for improving CNN classification performance',
        'doi': '10.1109/cac59555.2023.10451400',
        'venue': '2023 China Automation Congress (CAC), IEEE',
        'quartile': 'IEEE conference proceedings (no journal quartile; CORE ranking applies)',
        'provenance': 'ArXiv preprint of IEEE CAC 2023 paper',
        'rq': 'RQ1',
    },
    {
        'file': 'Luo2025_Improved_ConvNeXt_Tiny_Medical_Classification_ArXiv.pdf',
        'title': 'An Efficient Medical Image Classification Method Based on a Lightweight Improved ConvNeXt-Tiny Architecture',
        'doi': '10.48550/arXiv.2508.11532',
        'venue': 'arXiv preprint (cs.CV) 2025',
        'quartile': 'Preprint - no venue quartile; use as technical reference only',
        'provenance': 'ArXiv preprint',
        'rq': 'RQ3',
    },
    {
        'file': 'Mamun2025_Efficient_SkinCancer_CNN_Accuracy_Tradeoff_ArXiv.pdf',
        'title': 'Optimizing Deep Learning for Skin Cancer Classification: A Computationally Efficient CNN with Minimal Accuracy Trade-Off',
        'doi': '10.1109/ncim65934.2025.11159853',
        'venue': '2025 2nd International Conference on Next-Generation Computing, IoT and Machine Learning (NCIM), IEEE',
        'quartile': 'IEEE conference proceedings (no journal quartile)',
        'provenance': 'ArXiv preprint of IEEE NCIM 2025 paper',
        'rq': 'RQ3',
    },
    {
        'file': 'Shkolnikov2026_BitIdentical_MedicalDL_ArXiv.pdf',
        'title': 'Bit-Identical Medical Deep Learning via Structured Orthogonal Initialization',
        'doi': '10.48550/arXiv.2603.28040',
        'venue': 'arXiv preprint (cs.LG) 2026',
        'quartile': 'Preprint - no venue quartile; use as methodological reference only',
        'provenance': 'ArXiv preprint',
        'rq': 'RQ2',
    },
]

# rename to match manifest names
RENAMES = {
    'MultiStage_Feature_Decorrelation_CNN_ArXiv.pdf': 'Zhu2023_MultiStage_Feature_Decorrelation_CNN_ArXiv.pdf',
    'SmallOrgan_Segmentation_Benchmarking_LimitedData_ArXiv.pdf': 'Konrada2026_SmallOrgan_Benchmarking_LimitedData_BSPC.pdf',
    'BitIdentical_MedicalDL_Orthogonal_Init_ArXiv.pdf': 'Shkolnikov2026_BitIdentical_MedicalDL_ArXiv.pdf',
    'Efficient_SkinCancer_CNN_Accuracy_Tradeoff_ArXiv.pdf': 'Mamun2025_Efficient_SkinCancer_CNN_Accuracy_Tradeoff_ArXiv.pdf',
    'Chen2023_MultiScale_ConvNeXt_Fusion_Tampering_JVCIR_ArXiv.pdf': 'Zhu2024_MultiScale_ConvNeXt_Fusion_Tampering_JVCIR.pdf',
}
for old, new in RENAMES.items():
    o = os.path.join(OUT, old)
    n = os.path.join(OUT, new)
    if os.path.exists(o) and not os.path.exists(n):
        os.rename(o, n)
        print('renamed', old, '->', new)

with open(MANIFEST, 'r', encoding='utf-8') as f:
    manifest = json.load(f)
existing = {p['file'] for p in manifest}

for p in NEW:
    path = os.path.join(OUT, p['file'])
    if p['file'] in existing:
        print('skip (exists in manifest):', p['file'])
        continue
    if not os.path.exists(path):
        print('MISSING FILE:', p['file']); continue
    with open(path, 'rb') as f:
        data = f.read()
    p['bytes'] = len(data)
    p['sha256'] = hashlib.sha256(data).hexdigest()
    try:
        doc = fitz.open(path)
        p['pages'] = len(doc)
        doc.close()
    except Exception:
        p['pages'] = None
    p['status'] = 'validated' if not p.get('pdf_missing') else 'metadata_only_no_pdf'
    manifest.append(p)
    print('added to manifest:', p['file'], p['bytes'], 'bytes,', p['pages'], 'pages')

with open(MANIFEST, 'w', encoding='utf-8') as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
print('\nTotal manifest entries:', len(manifest))
