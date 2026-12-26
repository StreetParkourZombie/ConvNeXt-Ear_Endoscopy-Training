import docx
from pathlib import Path

# Cluster counts verified from notebooks
clusters_data = {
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
print("CURRENT DOCUMENT STRUCTURE")
print("=" * 80)

# Find section 6.9
section_69_index = None
for i, para in enumerate(doc.paragraphs):
    if '6.9' in para.text and 'Phân Tích' in para.text:
        section_69_index = i
        print(f"\nFound section 6.9 at paragraph {i}")
        print(f"Text: {para.text}")
        break

# Check if there are tables
print(f"\nTotal tables in document: {len(doc.tables)}")

# Print section 6.9 and surrounding content
if section_69_index:
    print(f"\nContent around section 6.9:")
    for i in range(section_69_index, min(section_69_index + 20, len(doc.paragraphs))):
        para = doc.paragraphs[i]
        print(f"{i}: {para.text[:100]}")

# Look for table 6.10
for i, table in enumerate(doc.tables):
    print(f"\n--- Table {i} ---")
    for row_idx, row in enumerate(table.rows[:3]):  # First 3 rows
        cells_text = [cell.text.strip() for cell in row.cells]
        print(f"Row {row_idx}: {cells_text}")

print("\n" + "=" * 80)
print("VERIFIED CLUSTER COUNTS FROM NOTEBOOKS")
print("=" * 80)
for mad, clusters in clusters_data.items():
    print(f"MAD < {mad}: {clusters} cụm")

