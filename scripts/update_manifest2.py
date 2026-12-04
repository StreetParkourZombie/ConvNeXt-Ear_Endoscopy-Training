import json
import hashlib
import os
import fitz

OUT = 'D:/Master Exers/Deep Learning/docs/References/Papers'
MANIFEST = os.path.join(OUT, '_manifest.json')

NEW = [
    {
        'file': 'Li2026_ConvNeXt_SwinTiny_DiabeticRetinopathy_FrontiersAI.pdf',
        'title': 'Fusion of ConvNeXt-Tiny and Swin-Tiny backbones: a comparative analysis for diabetic retinopathy classification',
        'doi': '10.3389/frai.2026.1812599',
        'venue': 'Frontiers in Artificial Intelligence',
        'quartile': 'Q1 (SCImago 2025: SJR 1.007, H-index 62)',
        'provenance': 'Publisher OA PDF (Frontiers)',
        'rq': 'RQ1 (anchor paper)',
        'authors': 'Paranthaman J., Pichandi S., Mohanty A.',
        'year': 2026,
    },
    {
        'file': 'Wang2026_MultiEncoder_ConvNeXt_SmoothAttentionalFusion_Neurocomputing.pdf',
        'title': 'Multi-encoder ConvNeXt network with smooth attentional feature fusion for multispectral semantic segmentation',
        'doi': '10.1016/j.neucom.2026.133533',
        'venue': 'Neurocomputing (Elsevier)',
        'quartile': 'Q1 (SCImago 2025: SJR 1.465, H-index 233)',
        'provenance': 'Publisher accepted version via Unpaywall',
        'rq': 'RQ1, RQ3',
        'authors': 'Ramos L.T., Sappa A.D.',
        'year': 2026,
    },
    {
        'file': 'Wang2026_MultiEncoder_ConvNeXt_SmoothAttentionalFusion_ArXiv.pdf',
        'title': 'Multi-encoder ConvNeXt network with smooth attentional feature fusion for multispectral semantic segmentation',
        'doi': '10.1016/j.neucom.2026.133533',
        'venue': 'arXiv preprint (cs.CV) 2602.10137',
        'quartile': 'Preprint - no venue quartile; duplicate of publisher PDF',
        'provenance': 'ArXiv preprint',
        'rq': 'RQ1, RQ3',
        'year': 2026,
        'duplicate_of': 'Wang2026_MultiEncoder_ConvNeXt_SmoothAttentionalFusion_Neurocomputing.pdf',
    },
    {
        'file': 'JAIC2026_ConvNeXt_TransferLearning_Canine_SkinDisease.pdf',
        'title': 'ConvNeXt with transfer learning for microscopic canine skin disease classification',
        'doi': '10.30871/jaic.v10i3.12792',
        'venue': 'Journal of Applied Informatics and Computing (Springer)',
        'quartile': 'NOT YET VERIFIED on SCImago - do not cite a quartile until checked',
        'provenance': 'Publisher OA PDF via Unpaywall',
        'rq': 'RQ1 (backup / related work)',
        'year': 2026,
    },
]

with open(MANIFEST, 'r', encoding='utf-8') as f:
    manifest = json.load(f)
existing = {p['file'] for p in manifest}

for p in NEW:
    path = os.path.join(OUT, p['file'])
    if p['file'] in existing:
        print('skip:', p['file']); continue
    if not os.path.exists(path):
        print('MISSING:', p['file']); continue
    data = open(path, 'rb').read()
    p['bytes'] = len(data)
    p['sha256'] = hashlib.sha256(data).hexdigest()
    try:
        doc = fitz.open(path); p['pages'] = len(doc); doc.close()
    except Exception:
        p['pages'] = None
    p['status'] = 'validated'
    manifest.append(p)
    print('added:', p['file'], p['bytes'], 'bytes,', p['pages'], 'pages')

# metadata-only entries (no PDF available)
META_ONLY = [
    {
        'file': 'Ren2025_Conv_SdMLPMixer_InformationFusion.pdf',
        'title': 'Conv-SdMLPMixer: A hybrid medical image classification network based on multi-branch CNN and multi-scale multi-dimensional MLP',
        'doi': '10.1016/j.inffus.2025.102937',
        'venue': 'Information Fusion (Elsevier), vol. 118, art. 102937',
        'quartile': 'Q1 (SCImago 2025: SJR 4.197, H-index 201)',
        'provenance': 'NO PDF - ScienceDirect blocked by bot detection. Metadata verified via Crossref + Semantic Scholar.',
        'rq': 'RQ1 (related work)',
        'status': 'metadata_only_no_pdf',
        'authors': 'Ren Z., Liu S., Wang L., Guo Z.',
        'year': 2025,
    },
    {
        'file': 'Akter2025_CBAM_ConvNeXt_BrainTumour_IETImageProcessing.pdf',
        'title': 'CBAM-ConvNeXt: Enhancing ConvNeXt With Channel and Spatial Attention for Accurate Brain Tumour Classification',
        'doi': '10.1049/ipr2.70251',
        'venue': 'IET Image Processing',
        'quartile': 'Q2 (SCImago 2025: SJR 0.569, H-index 74)',
        'provenance': 'NO PDF - Wiley Cloudflare 403. PDF URL from OpenAlex: onlinelibrary.wiley.com/doi/pdfdirect/10.1049/ipr2.70251',
        'rq': 'RQ1 (related work)',
        'status': 'metadata_only_no_pdf',
        'year': 2025,
    },
    {
        'file': 'Hasan2025_SAFF_ConvNeXt_KidneyDisease_IEEEAccess.pdf',
        'title': 'SAFF-ConvNeXt: A Scale-Aware Feature Fusion and SE-Attention Enhanced ConvNeXt Framework for Kidney Disease Detection in Medical Imaging',
        'doi': '10.1109/access.2025.3634972',
        'venue': 'IEEE Access',
        'quartile': 'Q1 (SCImago 2025: SJR 0.884, H-index 338)',
        'provenance': 'NO PDF - IEEE stampPDF returned empty body. Metadata via OpenAlex.',
        'rq': 'RQ1 (related work)',
        'status': 'metadata_only_no_pdf',
        'year': 2025,
    },
]
for p in META_ONLY:
    if p['file'] in existing:
        print('skip:', p['file']); continue
    p['bytes'] = None; p['sha256'] = None; p['pages'] = None
    manifest.append(p)
    print('added (metadata-only):', p['file'])

with open(MANIFEST, 'w', encoding='utf-8') as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
print('\nTotal manifest entries:', len(manifest))
