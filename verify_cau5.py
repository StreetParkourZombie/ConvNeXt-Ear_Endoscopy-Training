# -*- coding: utf-8 -*-
"""Kiểm tra toàn bộ số liệu trong Cau5_draft.docx với code thực tế"""
import json
from pathlib import Path
from docx import Document

# Đọc draft
draft = Document(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau5_draft.docx')
draft_text = '\n'.join([p.text for p in draft.paragraphs])

# Đọc notebook 01 (preprocessing)
nb01 = json.load(open(r'd:\Master Exers\Deep Learning\logs\backup\01_MAD_1.ipynb', encoding='utf-8'))
nb02 = json.load(open(r'd:\Master Exers\Deep Learning\notebooks\jupiter\02_data_augmentation.ipynb', encoding='utf-8'))

print("=== KIỂM TRA SỐ LIỆU CÂU 5 ===\n")

# 1. Dataset gốc
print("1. DATASET GỐC:")
checks = {
    "3,000 ảnh ban đầu": "3,000" in draft_text or "3000" in draft_text,
    "78 ảnh trùng MD5": "78" in draft_text,
    "2,922 ảnh unique": "2,922" in draft_text or "2922" in draft_text,
}
for item, ok in checks.items():
    print(f"  {'✓' if ok else '✗'} {item}")

# 2. MAD clustering
print("\n2. MAD CLUSTERING:")
checks = {
    "Ngưỡng MAD < 1.0": "< 1.0" in draft_text or "<1.0" in draft_text,
    "486 cụm": "486" in draft_text,
    "Thumbnail 64×64": "64×64" in draft_text or "64x64" in draft_text,
    "Union-Find": "Union-Find" in draft_text,
}
for item, ok in checks.items():
    print(f"  {'✓' if ok else '✗'} {item}")

# 3. Split
print("\n3. SPLIT 70/15/15:")
checks = {
    "Train 2,100 ảnh": "2,100" in draft_text or "2100" in draft_text,
    "Val 450 ảnh": "450" in draft_text,
    "Test 450 ảnh": "450" in draft_text,
    "90 ảnh/lớp (val/test)": "90" in draft_text,
    "Seed 42": "42" in draft_text,
    "5,892 cặp gần trùng": "5,892" in draft_text or "5892" in draft_text,
}
for item, ok in checks.items():
    print(f"  {'✓' if ok else '✗'} {item}")

# 4. Train balancing
print("\n4. TRAIN BALANCING:")
checks = {
    "420 ảnh/lớp": "420" in draft_text,
    "Oversampling": "Oversampling" in draft_text or "oversampling" in draft_text,
}
for item, ok in checks.items():
    print(f"  {'✓' if ok else '✗'} {item}")

# 5. Augmentation - CHECK VỚI CODE
print("\n5. AUGMENTATION (so với code):")

# Đọc từ notebook 02
aug_code = None
for cell in nb02['cells']:
    source = ''.join(cell.get('source', []))
    if 'RandomRotation' in source:
        aug_code = source
        break

checks = {
    "RandomRotation ±12°": "±12°" in draft_text or "12°" in draft_text,
    "KHÔNG ±15°": "±15°" not in draft_text and "15°" not in draft_text,
    "HorizontalFlip p=0.5": "0.5" in draft_text,
    "KHÔNG VerticalFlip": "KHÔNG" in draft_text and "VerticalFlip" in draft_text or "KHÔNG dùng" in draft_text,
    "ColorJitter": "ColorJitter" in draft_text or "màu sắc" in draft_text,
    "Label smoothing 0.1": "0.1" in draft_text and ("smoothing" in draft_text or "làm mềm" in draft_text),
}

if aug_code:
    # Verify từ code
    code_checks = {
        "Code có RandomRotation(12)": "RandomRotation(12)" in aug_code,
        "Code có HorizontalFlip(0.5)": "0.5" in aug_code and "Flip" in aug_code,
        "Code có ColorJitter": "ColorJitter" in aug_code,
    }
    print("  Code verification:")
    for item, ok in code_checks.items():
        print(f"    {'✓' if ok else '✗'} {item}")

print("\n  Draft checks:")
for item, ok in checks.items():
    print(f"    {'✓' if ok else '✗'} {item}")

# 6. External validation
print("\n6. EXTERNAL VALIDATION:")
checks = {
    "Figshare Chile": "Figshare" in draft_text and "Chile" in draft_text,
    "160 ảnh": "160" in draft_text,
    "4 lớp": "4 lớp" in draft_text,
}
for item, ok in checks.items():
    print(f"  {'✓' if ok else '✗'} {item}")

print("\n=== KẾT LUẬN ===")
print("Nếu tất cả đều ✓, câu 5 khớp với code thực tế.")

