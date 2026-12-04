import fitz
import re

BASE = 'D:/Master Exers/Deep Learning/docs/References/Papers'
for f, marker in [('Li2026_ConvNeXt_SwinTiny_DiabeticRetinopathy_FrontiersAI.pdf', 'TABLE 3'),
                  ('Konrada2026_SmallOrgan_Benchmarking_LimitedData_BSPC.pdf', 'seed')]:
    doc = fitz.open(f'{BASE}/{f}')
    txt = '\n'.join(p.get_text() for p in doc)
    doc.close()
    print('=' * 78)
    print(f)
    if marker == 'TABLE 3':
        i = txt.find('TABLE 3 Results for ConvNeXt-Tiny models')
        print(re.sub(r'[ \t]+', ' ', txt[i:i + 2200]))
    else:
        for m in list(re.finditer(r'seed', txt, re.I))[:3]:
            print('  ...', re.sub(r'\s+', ' ', txt[max(0, m.start()-400):m.start()+500]))
            print('  ---')
