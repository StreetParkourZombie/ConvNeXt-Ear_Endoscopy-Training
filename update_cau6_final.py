import docx
from pathlib import Path

# Verified cluster counts from notebooks
clusters_verified = {
    1: 486,
    2: 469,
    3: 435,
    4: 399,
    5: 379,
    6: 369
}

doc_path = Path(r'd:\Master Exers\Deep Learning\docs\Research\Instructors\Cau6_draft.docx')
doc = docx.Document(doc_path)

print("=" * 80)
print("UPDATING CAU6_DRAFT.DOCX")
print("=" * 80)

# 1. Add direct answer at beginning of Câu 6
print("\n1. Adding direct answer at paragraph 0...")
title_para = doc.paragraphs[0]
if title_para.text.strip() == "Câu 6: Kết Quả Thực Nghiệm":
    # Insert new paragraph after title
    new_para = doc.paragraphs[0]._element
    parent = new_para.getparent()
    new_p = docx.oxml.shared.OxmlElement('w:p')
    parent.insert(parent.index(new_para) + 1, new_p)
    
    # Add content
    p = doc.paragraphs[1]
    p.text = "Với ngưỡng MAD < 1.0 (chặt chẽ nhất, giữ đa dạng cao nhất), hệ thống phát hiện 486 cụm độc lập sau loại duplicate. Mô hình đề xuất SGA-Fusion (Model D) đạt macro-F1 0,9430 trên test set 450 ảnh, cải thiện 3,71 điểm so baseline ConvNeXt-Tiny (Model A: 0,9059), với latency chỉ 10,33 ms. Model D tổng quát tốt nhất khi test Figshare Chile (giảm 2,17 điểm), trong khi Model E (Uncertainty Fusion) dù đạt F1 cao nhất (0,9669) nhưng overfit (giảm 7,16 điểm ngoài). Models B/C (fusion đơn giản) thất bại do latency tăng gấp 4-5 lần và mất thông tin spatial."
    print(f"   Added answer paragraph")

# 2. Update Table 9 (Bảng 6.10) - MAD threshold comparison
print("\n2. Updating Table 9 (Bảng 6.10 - MAD thresholds)...")
table_69 = doc.tables[9]

# Check current data
print("   Current table data:")
for row_idx in range(min(7, len(table_69.rows))):
    row = table_69.rows[row_idx]
    if row_idx == 0:
        print(f"   Row {row_idx} (header): {[c.text.strip() for c in row.cells[:3]]}")
    else:
        cells = [c.text.strip() for c in row.cells[:3]]
        print(f"   Row {row_idx}: MAD={cells[0]}, Clusters={cells[1]}")

# Update clusters column
for row_idx, mad_val in enumerate([1, 2, 3, 4, 5, 6], start=1):
    if row_idx < len(table_69.rows):
        # Column 2 is clusters (after MAD column)
        table_69.rows[row_idx].cells[2].text = str(clusters_verified[mad_val])
        print(f"   Updated Row {row_idx}: MAD={mad_val} → Clusters={clusters_verified[mad_val]}")

# 3. Update paragraph 70 - fix wrong cluster numbers
print("\n3. Updating paragraph 70 (wrong cluster counts in text)...")
para_70 = doc.paragraphs[70]
old_text = para_70.text
new_text = old_text.replace("220 (MAD=4)", "399 (MAD=4)").replace("155 (MAD=6)", "369 (MAD=6)")
para_70.text = new_text
print(f"   Old: ...220 (MAD=4) hay 155 (MAD=6)...")
print(f"   New: ...399 (MAD=4) hay 369 (MAD=6)...")

# 4. Update paragraph 79 - fix MAD=4 cluster count
print("\n4. Updating paragraph 79 (MAD=4 cluster count)...")
para_79 = doc.paragraphs[79]
old_text = para_79.text
new_text = old_text.replace("(220 clusters)", "(399 clusters)")
para_79.text = new_text
print(f"   Old: ...MAD=4 (220 clusters)...")
print(f"   New: ...MAD=4 (399 clusters)...")

# Save document
output_path = doc_path.parent / "Cau6_draft_updated.docx"
doc.save(output_path)

print("\n" + "=" * 80)
print(f"SAVED TO: {output_path}")
print("=" * 80)
print("\nSUMMARY:")
print("✓ Added direct answer at beginning of Câu 6")
print("✓ Updated Table 6.10 cluster counts (all 6 MAD thresholds)")
print("✓ Fixed paragraph 70: MAD=4 (220→399), MAD=6 (155→369)")
print("✓ Fixed paragraph 79: MAD=4 (220→399)")

