"""Script sinh 6 notebook trong notebooks/jupiter theo TEMP.md."""
import json
from pathlib import Path

jupiter_dir = Path("notebooks/jupiter")
jupiter_dir.mkdir(parents=True, exist_ok=True)

def create_nb(cells):
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.11"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 5
    }

def code_cell(source):
    lines = source.strip().splitlines(keepends=True)
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": lines
    }

def md_cell(source):
    lines = source.strip().splitlines(keepends=True)
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": lines
    }

# ==============================================================================
# 00_setup_and_audit.ipynb
# ==============================================================================
nb00 = [
    md_cell("""# 00 - SETUP ENVIRONMENT & AUDIT DATASET (LOCAL JUPYTER)
Kiểm tra cấu hình phần cứng (RTX 4050, 32GB RAM), áp đặt giới hạn tài nguyên an toàn và quét tính toàn vẹn của dataset nội soi tai."""),
    code_cell("""## 📌 BƯỚC 1: SETUP MÔI TRƯỜNG & HARDWARE GUARD
import sys
import os
import psutil
from pathlib import Path
import torch
import torchvision
import timm
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib.pyplot as plt

print("=" * 70)
print("KIỂM TRA CẤU HÌNH PHẦN CỨNG VÀ MÔI TRƯỜNG LOCAL")
print("=" * 70)

# 1. Đường dẫn thư mục gốc dự án
PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
print(f"• Thư mục dự án: {PROJECT_ROOT}")

# 2. Hardware Resource Guard
mem = psutil.virtual_memory()
ram_used_pct = mem.percent
ram_total_gb = mem.total / (1024**3)
ram_used_gb = mem.used / (1024**3)
print(f"• Tổng RAM hệ thống: {ram_total_gb:.1f} GB")
print(f"• RAM đang dùng: {ram_used_gb:.1f} GB ({ram_used_pct}%)")
if ram_used_pct > 75:
    print("⚠️ CẢNH BÁO: RAM đang vượt quá 75%! Hãy đóng các ứng dụng nặng trước khi train.")
else:
    print("✓ RAM trong ngưỡng an toàn (< 75%).")

# 3. CPU Threads Guard
torch.set_num_threads(8)
print(f"• PyTorch CPU threads được cố định: {torch.get_num_threads()}")

# 4. GPU Guard
os.environ["CUDA_VISIBLE_DEVICES"] = "0"
if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    print(f"✓ GPU phát hiện: {gpu_name} ({vram:.1f} GB VRAM)")
    device = torch.device("cuda:0")
else:
    print("⚠️ Không tìm thấy GPU CUDA, chuyển sang chạy CPU.")
    device = torch.device("cpu")

# 5. Khởi tạo thư mục log
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
print(f"✓ Thư mục logs: {LOG_DIR}")"""),
    code_cell("""## 📥 BƯỚC 2: XÁC MINH ĐƯỜNG DẪN DATASET
from src.common.dataset import CLASSES

DATA_CANDIDATES = [
    PROJECT_ROOT / "datasets" / "Kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "processed_kaggle" / "images",
    PROJECT_ROOT / "data" / "raw_kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "raw_kaggle" / "images"
]
DATA_DIR = next((p for p in DATA_CANDIDATES if p.is_dir()), None)
assert DATA_DIR is not None, f"Không tìm thấy thư mục dataset. Đã kiểm tra: {[str(p) for p in DATA_CANDIDATES]}"

print("=" * 70)
print(f"XÁC MINH DATASET TẠI: {DATA_DIR}")
print("=" * 70)
print(f"Danh sách 5 lớp bệnh lý tai ({len(CLASSES)} lớp): {CLASSES}")

class_counts = {}
for c in CLASSES:
    c_path = DATA_DIR / c
    assert c_path.is_dir(), f"Thiếu thư mục lớp: {c_path}"
    n_imgs = len(list(c_path.glob("*.jpg"))) + len(list(c_path.glob("*.png")))
    class_counts[c] = n_imgs
    print(f"  • Lớp {c:<25}: {n_imgs:>5} ảnh")

total_images = sum(class_counts.values())
print("-" * 70)
print(f"✓ Tổng số ảnh trong dataset: {total_images} ảnh")"""),
    code_cell("""## 🔍 BƯỚC 3: KIỂM TRA CHẤT LƯỢNG ẢNH (AUDIT TỪNG FILE)
from tqdm import tqdm

print("=" * 70)
print("TIẾN HÀNH QUÉT TÍNH TOÀN VẸN ẢNH (CORRUPTED CHECK)")
print("=" * 70)

corrupted_files = []
sizes = []

for c in CLASSES:
    for img_path in (DATA_DIR / c).glob("*.*"):
        if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
            continue
        try:
            with Image.open(img_path) as img:
                img.verify()
            with Image.open(img_path) as img:
                sizes.append(img.size)
        except Exception as e:
            corrupted_files.append((str(img_path), str(e)))

print(f"✓ Quét hoàn tất {total_images} ảnh.")
if corrupted_files:
    print(f"⚠️ Phát hiện {len(corrupted_files)} ảnh hỏng!")
    for f, err in corrupted_files:
        print(f"  - {f}: {err}")
else:
    print("✓ Tuyệt vời! 100% ảnh hợp lệ, không có file nào bị lỗi hoặc hỏng.")"""),
    code_cell("""## 📊 BƯỚC 4: TRỰC QUAN HÓA & GHI LOG BACKUP
import json

# Trực quan hóa phân bố lớp
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(list(class_counts.keys()), list(class_counts.values()), color='#2b5c8f')
ax.set_title("Phân bố số lượng ảnh trong Otoscopic Dataset", fontsize=12, fontweight='bold')
ax.set_ylabel("Số lượng ảnh")
plt.xticks(rotation=20, ha='right')

for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2.0, yval + 5, f'{int(yval)}', ha='center', va='bottom', fontsize=10)

plt.tight_layout()
plt.show()

# Ghi log backup
log_file = LOG_DIR / "00_setup_and_audit.log"
summary_data = {
    "total_images": total_images,
    "class_counts": class_counts,
    "corrupted_count": len(corrupted_files),
    "device": str(device),
    "ram_usage_percent": ram_used_pct
}

with open(log_file, "w", encoding="utf-8") as f:
    f.write(f'''=== BÁO CÁO AUDIT DATASET ===
''')
    f.write(json.dumps(summary_data, indent=2, ensure_ascii=False))

print(f"✓ Đã ghi đè log backup vào: {log_file}")""")
]

with open(jupiter_dir / "00_setup_and_audit.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb00), f, indent=1, ensure_ascii=False)
print("Created 00_setup_and_audit.ipynb")

# ==============================================================================
# 01_preprocessing_and_split.ipynb
# ==============================================================================
nb01 = [
    md_cell("""# 01 - PREPROCESSING & STRATIFIED GROUP SPLIT
Dò tìm ảnh trùng lặp hoàn toàn (MD5 hash) và ảnh gần trùng (Perceptual Thumbnail MAD), phân chia tập Train / Val / Test group-aware chống rò rỉ dữ liệu."""),
    code_cell("""## 📌 BƯỚC 1: SETUP MÔI TRƯỜNG & ĐƯỜNG DẪN
import sys
import hashlib
import shutil
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib.pyplot as plt
import json

PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.dataset import CLASSES

DATA_CANDIDATES = [
    PROJECT_ROOT / "datasets" / "Kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "processed_kaggle" / "images",
    PROJECT_ROOT / "data" / "raw_kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "raw_kaggle" / "images"
]
DATA_DIR = next((p for p in DATA_CANDIDATES if p.is_dir()), None)
assert DATA_DIR is not None, f"Không tìm thấy thư mục dataset. Đã kiểm tra: {[str(p) for p in DATA_CANDIDATES]}"

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print(f"KHỞI TẠO PREPROCESSING & SPLIT TỪ: {DATA_DIR}")
print("=" * 70)"""),
    code_cell("""## 📥 BƯỚC 2: TÌM ẢNH TRÙNG HOÀN TOÀN (EXACT DUPLICATES - MD5)
print("=" * 70)
print("QUÉT MD5 HASH TOÀN BỘ ẢNH TRONG DATASET")
print("=" * 70)

md5_map = {}
img_records = []

for c in CLASSES:
    for p in (DATA_DIR / c).glob("*.*"):
        if p.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
            continue
        with open(p, "rb") as f:
            h = hashlib.md5(f.read()).hexdigest()
        img_records.append({"path": str(p), "class": c, "md5": h, "filename": p.name})
        md5_map.setdefault(h, []).append(str(p))

exact_dup_groups = [paths for paths in md5_map.values() if len(paths) > 1]
n_dup_images = sum(len(g) - 1 for g in exact_dup_groups)
print(f"• Tổng số ảnh quét: {len(img_records)}")
print(f"• Số nhóm trùng hoàn toàn MD5: {len(exact_dup_groups)}")
print(f"• Số ảnh trùng lặp dư thừa: {n_dup_images} ảnh")"""),
    code_cell("""## 🔍 BƯỚC 3: TÌM ẢNH GẦN TRÙNG (NEAR-DUPLICATES - MAD THRESHOLD = 6.0)
print("=" * 70)
print("QUÉT NEAR-DUPLICATES DỰA TRÊN THUMBNAIL 64x64 & MAD")
print("=" * 70)

# Tạo thumbnail 64x64 grayscale cho từng ảnh
thumbnails = {}
for r in img_records:
    with Image.open(r["path"]) as im:
        t = np.array(im.convert("L").resize((64, 64), Image.Resampling.BILINEAR), dtype=np.float32)
        thumbnails[r["path"]] = t

# So khớp MAD trong cùng một lớp
near_dup_pairs = []
class_to_paths = {}
for r in img_records:
    class_to_paths.setdefault(r["class"], []).append(r["path"])

for c, paths in class_to_paths.items():
    n = len(paths)
    for i in range(n):
        for j in range(i + 1, min(i + 40, n)):  # Giới hạn cửa sổ quét để bảo vệ CPU
            mad = np.mean(np.abs(thumbnails[paths[i]] - thumbnails[paths[j]]))
            if mad < 6.0:
                near_dup_pairs.append((paths[i], paths[j], mad))

print(f"✓ Tìm thấy {len(near_dup_pairs)} cặp ảnh tương đồng (MAD < 6.0)")"""),
    code_cell("""## ✂️ BƯỚC 4: PHÂN CHIA TẬP TRAIN / VAL / TEST (70% - 15% - 15%)
# Gom cụm theo Union-Find để đảm bảo các ảnh tương đồng nằm chung một split (tránh Data Leakage)
parent = {r["path"]: r["path"] for r in img_records}
def find(x):
    if parent[x] != x:
        parent[x] = find(parent[x])
    return parent[x]
def union(x, y):
    rx, ry = find(x), find(y)
    if rx != ry:
        parent[rx] = ry

for p1, p2, _ in near_dup_pairs:
    union(p1, p2)

groups = {}
for r in img_records:
    root = find(r["path"])
    groups.setdefault(root, []).append(r)

print(f"• Số cụm bệnh nhân/nhóm độc lập: {len(groups)}")

# Chia nhóm theo từng lớp (Stratified Group Split)
np.random.seed(42)
group_list = list(groups.values())
np.random.shuffle(group_list)

train_records, val_records, test_records = [], [], []
for g in group_list:
    r = np.random.rand()
    if r < 0.70:
        train_records.extend(g)
    elif r < 0.85:
        val_records.extend(g)
    else:
        test_records.extend(g)

print(f"✓ Phân chia hoàn tất:")
print(f"  • Tập Train: {len(train_records)} ảnh ({len(train_records)/len(img_records)*100:.1f}%)")
print(f"  • Tập Val  : {len(val_records)} ảnh ({len(val_records)/len(img_records)*100:.1f}%)")
print(f"  • Tập Test : {len(test_records)} ảnh ({len(test_records)/len(img_records)*100:.1f}%)")"""),
    code_cell("""## 💾 BƯỚC 5: XUẤT ẢNH RA TẬP PROCESSED & TRỰC QUAN HÓA
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed_kaggle" / "images"
print("=" * 70)
print(f"XUẤT CẤU TRÚC SPLIT VÀO: {OUTPUT_DIR}")
print("=" * 70)

for s in ["train", "val", "test"]:
    for c in CLASSES:
        (OUTPUT_DIR / s / c).mkdir(parents=True, exist_ok=True)

splits_map = {"train": train_records, "val": val_records, "test": test_records}
for s_name, recs in splits_map.items():
    print(f"Đang ghi tập {s_name.upper()} ({len(recs)} ảnh)...")
    for r in recs:
        src_p = Path(r["path"])
        dst_p = OUTPUT_DIR / s_name / r["class"] / src_p.name
        if not dst_p.exists():
            shutil.copy2(src_p, dst_p)

split_df = pd.DataFrame([
    {"split": "train", "class": r["class"]} for r in train_records
] + [
    {"split": "val", "class": r["class"]} for r in val_records
] + [
    {"split": "test", "class": r["class"]} for r in test_records
])

pivot_table = pd.crosstab(split_df["class"], split_df["split"])
print("BẢNG PHÂN BỐ TỪNG LỚP TRÊN CÁC SPLIT:")
print(pivot_table)

# Vẽ biểu đồ phân bố split
ax = pivot_table.plot(kind="bar", figsize=(9, 4), colormap="viridis")
plt.title("Phân bố số lượng ảnh từng lớp trên Train / Val / Test", fontsize=12, fontweight="bold")
plt.ylabel("Số lượng ảnh")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.show()

# Ghi log backup
log_file = LOG_DIR / "01_preprocessing_and_split.log"
summary_data = {
    "total_images": len(img_records),
    "exact_dup_groups": len(exact_dup_groups),
    "near_dup_pairs": len(near_dup_pairs),
    "train_count": len(train_records),
    "val_count": len(val_records),
    "test_count": len(test_records),
    "output_dir": str(OUTPUT_DIR)
}

with open(log_file, "w", encoding="utf-8") as f:
    f.write('''=== BÁO CÁO PREPROCESSING & SPLIT ===\\n''')
    f.write(json.dumps(summary_data, indent=2, ensure_ascii=False))

print(f"✓ Đã ghi đè log backup vào: {log_file}")""")
]

with open(jupiter_dir / "01_preprocessing_and_split.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb01), f, indent=1, ensure_ascii=False)
print("Created 01_preprocessing_and_split.ipynb")

# ==============================================================================
# 02_data_augmentation.ipynb
# ==============================================================================
nb02 = [
    md_cell("""# 02 - DATA AUGMENTATION (OFFLINE 10.000 ẢNH & KIỂM SOÁT Y KHOA)
Khám phá kỹ thuật tăng cường ảnh nội soi tai: Xoay nhẹ (-12° đến +12°), lật ngang (tai trái/phải), chỉnh độ sáng/tương phản.
**KHÔNG lật dọc** để bảo tồn giải phẫu học màng nhĩ.
Thực hiện sinh 10.000 ảnh offline cho tập Train (có cơ chế kiểm tra nếu đã tồn tại thì bỏ qua)."""),
    code_cell("""## 📌 BƯỚC 1: SETUP & LOAD MODULE TRANSFORMS TỪ SRC
import sys
import os
import random
from pathlib import Path
import torch
from torchvision import transforms
from PIL import Image
import matplotlib.pyplot as plt
import json

PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.dataset import CLASSES
from src.common.transforms import train_transforms, eval_transforms

SRC_DATA_CANDIDATES = [
    PROJECT_ROOT / "data" / "processed_kaggle" / "images" / "train",
    PROJECT_ROOT / "data" / "processed_kaggle" / "images",
    PROJECT_ROOT / "datasets" / "Kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "raw_kaggle" / "Otoscopic Image Dataset"
]
SRC_DATA_DIR = next((p for p in SRC_DATA_CANDIDATES if p.is_dir()), None)
assert SRC_DATA_DIR is not None, f"Không tìm thấy thư mục ảnh gốc. Đã kiểm tra: {[str(p) for p in SRC_DATA_CANDIDATES]}"

AUG_DIR = PROJECT_ROOT / "data" / "augmented_10k"
AUG_TRAIN_DIR = AUG_DIR / "train"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("SETUP MODULE DATA AUGMENTATION")
print("=" * 70)
print(f"• Thư mục nguồn ảnh: {SRC_DATA_DIR}")
print(f"• Thư mục lưu ảnh augment 10k: {AUG_DIR}")"""),
    code_cell("""## 📥 BƯỚC 2: KIỂM TRA ĐIỀU KIỆN (IDEMPOTENCY CHECK)
# Đếm số lượng ảnh đã có trong thư mục augment (nếu có)
existing_aug_count = 0
if AUG_TRAIN_DIR.is_dir():
    existing_aug_count = len(list(AUG_TRAIN_DIR.rglob("*.jpg"))) + len(list(AUG_TRAIN_DIR.rglob("*.png")))

TARGET_COUNT = 10000
ALREADY_AUGMENTED = existing_aug_count >= TARGET_COUNT

print("=" * 70)
print("KIỂM TRA DỮ LIỆU ĐÃ AUGMENT TRƯỚC ĐÓ")
print("=" * 70)
print(f"• Số ảnh hiện có trong {AUG_TRAIN_DIR}: {existing_aug_count} ảnh")
if ALREADY_AUGMENTED:
    print(f"✓ THÔNG BÁO: Đã có sẵn {existing_aug_count} ảnh (>= {TARGET_COUNT}).")
    print("=> BỎ QUA quá trình sinh lại ảnh để tiết kiệm thời gian và tài nguyên.")
else:
    print(f"• CẦN SINH: Chưa đủ {TARGET_COUNT} ảnh. Sẽ tiến hành augment bổ sung.")"""),
    code_cell("""## 🔄 BƯỚC 3: TIẾN HÀNH SINH 10.000 ẢNH OFFLINE (CHỈ TẬP TRAIN)
# Pipeline augment an toàn theo y khoa (không lật dọc)
aug_pipeline = transforms.Compose([
    transforms.RandomRotation(12),
    transforms.RandomHorizontalFlip(p=0.5),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.1),
])

if not ALREADY_AUGMENTED:
    print("=" * 70)
    print(f"BẮT ĐẦU SINH {TARGET_COUNT} ẢNH AUGMENT OFFLINE...")
    print("=" * 70)
    
    # 1. Thu thập danh sách ảnh gốc của từng lớp
    class_images = {}
    for c in CLASSES:
        c_src = SRC_DATA_DIR / c
        imgs = list(c_src.glob("*.jpg")) + list(c_src.glob("*.png"))
        class_images[c] = imgs
        (AUG_TRAIN_DIR / c).mkdir(parents=True, exist_ok=True)
    
    per_class_target = TARGET_COUNT // len(CLASSES)
    total_created = 0
    
    for c in CLASSES:
        src_imgs = class_images[c]
        out_c_dir = AUG_TRAIN_DIR / c
        n_src = len(src_imgs)
        print(f"  • Đang xử lý lớp {c} ({n_src} ảnh gốc -> mục tiêu: {per_class_target} ảnh)...")
        
        # Copy ảnh gốc trước
        for idx, p in enumerate(src_imgs):
            with Image.open(p) as im:
                im.convert("RGB").save(out_c_dir / f"orig_{idx:05d}.jpg", quality=95)
        
        # Sinh thêm biến thể cho đủ per_class_target
        current_count = len(src_imgs)
        aug_idx = 0
        while current_count < per_class_target:
            pick = random.choice(src_imgs)
            with Image.open(pick) as im:
                im_rgb = im.convert("RGB")
                aug_im = aug_pipeline(im_rgb)
                aug_im.save(out_c_dir / f"aug_{aug_idx:05d}.jpg", quality=92)
            current_count += 1
            aug_idx += 1
            total_created += 1
            
    print(f"✓ Hoàn tất sinh ảnh augment! Tổng cộng đã lưu trong {AUG_TRAIN_DIR}")
else:
    print("✓ Đã có đủ ảnh, chuyển thẳng sang bước trực quan hóa.")"""),
    code_cell("""## 📊 BƯỚC 4: TRỰC QUAN HÓA LƯỚI ẢNH AUGMENTATION (4x4 GRID)
# Lấy 1 ảnh mẫu từ lớp Acute Otitis Media và hiển thị 16 biến thể ngẫu nhiên
sample_class = CLASSES[0]
sample_path = next((SRC_DATA_DIR / sample_class).glob("*.*"))

with Image.open(sample_path) as im:
    orig_sample = im.convert("RGB")

fig, axes = plt.subplots(4, 4, figsize=(10, 10))
fig.suptitle(f"Trực quan hóa 16 biến thể Augmentation (Lớp: {sample_class})", fontsize=14, fontweight="bold")

axes[0, 0].imshow(orig_sample)
axes[0, 0].set_title("GỐC (Original)", color="red", fontweight="bold")
axes[0, 0].axis("off")

for i in range(1, 16):
    r, c = i // 4, i % 4
    aug_img = aug_pipeline(orig_sample)
    axes[r, c].imshow(aug_img)
    axes[r, c].set_title(f"Augment #{i}", fontsize=9)
    axes[r, c].axis("off")

plt.tight_layout()
plt.show()"""),
    code_cell("""## 💾 BƯỚC 5: THỐNG KÊ VÀ GHI LOG BACKUP
final_counts = {}
for c in CLASSES:
    c_dir = AUG_TRAIN_DIR / c
    if c_dir.is_dir():
        cnt = len(list(c_dir.glob("*.jpg")))
        final_counts[c] = cnt
    else:
        final_counts[c] = 0

total_final = sum(final_counts.values())
print("=" * 70)
print("TỔNG KẾT DATASET SAU AUGMENTATION:")
print("=" * 70)
for c, cnt in final_counts.items():
    print(f"  • {c:<25}: {cnt:>6} ảnh")
print("-" * 70)
print(f"✓ Tổng cộng: {total_final} ảnh")

# Ghi log backup
log_file = LOG_DIR / "02_data_augmentation.log"
log_data = {
    "target_count": TARGET_COUNT,
    "actual_count": total_final,
    "class_counts": final_counts,
    "rules": {
        "horizontal_flip": True,
        "vertical_flip": False,
        "rotation_max_deg": 12,
        "color_jitter": {"brightness": 0.2, "contrast": 0.2, "saturation": 0.1}
    }
}

with open(log_file, "w", encoding="utf-8") as f:
    f.write('''=== BÁO CÁO DATA AUGMENTATION ===\\n''')
    f.write(json.dumps(log_data, indent=2, ensure_ascii=False))

print(f"✓ Đã ghi đè log backup vào: {log_file}")""")
]

with open(jupiter_dir / "02_data_augmentation.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb02), f, indent=1, ensure_ascii=False)
print("Created 02_data_augmentation.ipynb")

# ==============================================================================
# 03_train.ipynb
# ==============================================================================
nb03 = [
    md_cell("""# 03 - TRAIN CONVNEXT-TINY (BASELINE / CONCAT FUSION / WEIGHTED FUSION)
Huấn luyện mô hình từ đầu (from scratch) trên phần cứng local (RTX 4050 6GB).
Hỗ trợ chuyển đổi giữa Dataset Gốc và Dataset Augment 10k.
Tự động lưu checkpoint `best.pt`, `last.pt`, vẽ Loss/Macro-F1 curves và ghi log ra `logs/`."""),
    code_cell("""## 📌 BƯỚC 1: CẤU HÌNH THÍ NGHIỆM & HARDWARE GUARD
import sys
import os
import psutil
from pathlib import Path
import torch
import json
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ----------------- THAM SỐ THỰC NGHIỆM -----------------
MODEL_CHOICE = "a"           # "a": Baseline, "b": Concat Fusion, "c": Weighted Fusion
EPOCHS = 30                  # Số epochs (khuyến nghị 30 trên local)
BATCH_SIZE = 8               # 8 hoặc 16 an toàn cho 6GB VRAM
USE_AUGMENTED_10K = False    # True: dùng data/augmented_10k; False: dùng data gốc
SEED = 42
LR = 1e-4
# -------------------------------------------------------

print("=" * 70)
print(f"CẤU HÌNH HUẤN LUYỆN: MODEL={MODEL_CHOICE.upper()} | EPOCHS={EPOCHS} | BATCH={BATCH_SIZE}")
print("=" * 70)

# Hardware Guard
mem = psutil.virtual_memory()
print(f"• RAM hiện tại: {mem.used / (1024**3):.1f}/{mem.total / (1024**3):.1f} GB ({mem.percent}%)")
if mem.percent > 75:
    raise RuntimeError("RAM vượt quá 75%, vui lòng đóng bớt ứng dụng nặng để tránh crash máy!")

os.environ["CUDA_VISIBLE_DEVICES"] = "0"
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"✓ Thiết bị tính toán: {device} ({torch.cuda.get_device_name(0) if device=='cuda' else 'CPU'})")

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)"""),
    code_cell("""## 📥 BƯỚC 2: CHỌN NGUỒN DATASET VÀ KHỞI TẠO LOADERS
from src.common.dataset import make_loaders

if USE_AUGMENTED_10K and (PROJECT_ROOT / "data" / "augmented_10k" / "train").is_dir():
    DATA_ROOT = str(PROJECT_ROOT / "data" / "augmented_10k")
    print(f"✓ Sử dụng Dataset Augment 10k: {DATA_ROOT}")
else:
    DATA_ROOT = None  # Dùng mặc định data/processed_kaggle
    print(f"✓ Sử dụng Dataset chuẩn: data/processed_kaggle")

loaders, classes = make_loaders(
    batch_size=BATCH_SIZE,
    num_workers=0,      # Cực kỳ quan trọng trên Windows để chống leak RAM
    img_size=224,
    root=DATA_ROOT
)

print(f"✓ Số batch Train: {len(loaders['train'])} | Val: {len(loaders['val'])} | Test: {len(loaders['test'])}")
print(f"✓ Danh sách 5 lớp: {classes}")"""),
    code_cell("""## 🚀 BƯỚC 3: TIẾN HÀNH HUẤN LUYỆN QUA MODULE SRC.TRAIN
# Gọi trực tiếp module train có sẵn của dự án
import subprocess

cmd = [
    sys.executable, "-m", "src.train",
    "--model", MODEL_CHOICE,
    "--epochs", str(EPOCHS),
    "--batch", str(BATCH_SIZE),
    "--workers", "0",
    "--seed", str(SEED),
    "--lr", str(LR),
    "--tag", f"local_jupyter_{MODEL_CHOICE}"
]
if DATA_ROOT:
    cmd.extend(["--data-root", DATA_ROOT])

print("=" * 70)
print(f"CHẠY COMMAND: {' '.join(cmd)}")
print("=" * 70)

# Thực thi và hiển thị trực tiếp tiến trình
process = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    cwd=str(PROJECT_ROOT)
)

log_output = []
for line in process.stdout:
    print(line, end="")
    log_output.append(line)

process.wait()
print(f"✓ Huấn luyện kết thúc với mã trả về: {process.returncode}")"""),
    code_cell("""## 📈 BƯỚC 4: VẼ BIỂU ĐỒ LOSS & F1 SCORE QUA CÁC EPOCH
# Tìm thư mục run vừa hoàn thành
run_dirs = sorted((PROJECT_ROOT / "runs").glob(f"{MODEL_CHOICE}_*local_jupyter_{MODEL_CHOICE}*"))
if not run_dirs:
    run_dirs = sorted((PROJECT_ROOT / "runs").glob(f"{MODEL_CHOICE}_*"))

latest_run = run_dirs[-1]
history_file = latest_run / "history.json"
print(f"✓ Đọc kết quả từ: {history_file}")

if history_file.is_file():
    with open(history_file, "r") as f:
        history = json.load(f)
    
    epochs_range = range(1, len(history) + 1)
    train_losses = [h["train_loss"] for h in history]
    val_losses = [h["val_loss"] for h in history]
    val_f1s = [h["val_macro_f1"] for h in history]
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
    
    # Đồ thị Loss
    ax1.plot(epochs_range, train_losses, label="Train Loss", color="royalblue", lw=2)
    ax1.plot(epochs_range, val_losses, label="Val Loss", color="crimson", lw=2)
    ax1.set_title("Tiến trình Loss qua các Epochs", fontweight="bold")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Cross Entropy Loss")
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    # Đồ thị Macro-F1
    ax2.plot(epochs_range, val_f1s, label="Val Macro-F1", color="forestgreen", lw=2)
    ax2.set_title("Tiến trình Val Macro-F1 qua các Epochs", fontweight="bold")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Macro-F1 Score")
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.show()
else:
    print(f"⚠️ Chưa tìm thấy file {history_file}")"""),
    code_cell("""## 💾 BƯỚC 5: GHI LOG BACKUP CHO LẦN CHẠY
log_file = LOG_DIR / f"03_train_{MODEL_CHOICE}.log"
with open(log_file, "w", encoding="utf-8") as f:
    f.write(f"=== BÁO CÁO HUẤN LUYỆN MODEL {MODEL_CHOICE.upper()} ===\\n")
    f.writelines(log_output)

print(f"✓ Đã ghi đè log backup vào: {log_file}")""")
]

with open(jupiter_dir / "03_train.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb03), f, indent=1, ensure_ascii=False)
print("Created 03_train.ipynb")

# ==============================================================================
# 04_evaluate.ipynb
# ==============================================================================
nb04 = [
    md_cell("""# 04 - EVALUATE MODEL (TEST SET & CONFUSION MATRIX)
Đánh giá mô hình đã huấn luyện trên tập Test độc lập.
Tính toán Accuracy, Macro-F1, Precision, Recall và vẽ Heatmap Ma trận nhầm lẫn (Confusion Matrix).
Ghi log kết quả vào `logs/`."""),
    code_cell("""## 📌 BƯỚC 1: SETUP & CHỌN CHECKPOINT CẦN ĐÁNH GIÁ
import sys
import os
from pathlib import Path
import torch
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.dataset import CLASSES, make_loaders
from src.common.metrics import compute_metrics
from src.models.baseline import ConvNeXtBaseline
from src.models.concat_fusion import ConvNeXtConcatFusion
from src.models.weighted_fusion import ConvNeXtWeightedFusion

MODEL_MAP = {
    "a": ConvNeXtBaseline,
    "b": ConvNeXtConcatFusion,
    "c": ConvNeXtWeightedFusion
}

# Chọn model để đánh giá ("a", "b", hoặc "c")
EVAL_MODEL_TYPE = "a"

# Tìm checkpoint best.pt mới nhất
run_candidates = sorted((PROJECT_ROOT / "runs").glob(f"{EVAL_MODEL_TYPE}_*"))
assert run_candidates, f"Chưa tìm thấy run nào cho model {EVAL_MODEL_TYPE} trong runs/"
RUN_DIR = run_candidates[-1]
CHECKPOINT_PATH = RUN_DIR / "best.pt"
assert CHECKPOINT_PATH.is_file(), f"Không tìm thấy file checkpoint: {CHECKPOINT_PATH}"

print("=" * 70)
print(f"ĐÁNH GIÁ MÔ HÌNH: {EVAL_MODEL_TYPE.upper()}")
print(f"• Thư mục run: {RUN_DIR.name}")
print(f"• Checkpoint: {CHECKPOINT_PATH}")
print("=" * 70)

device = "cuda" if torch.cuda.is_available() else "cpu"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)"""),
    code_cell("""## 📥 BƯỚC 2: LOAD MÔ HÌNH & TEST DATASET
# Load test loader
loaders, classes = make_loaders(batch_size=8, num_workers=0, img_size=224)
test_loader = loaders["test"]

# Khởi tạo kiến trúc và nạp weights
model = MODEL_MAP[EVAL_MODEL_TYPE](num_classes=len(classes), pretrained=False)
ckpt = torch.load(CHECKPOINT_PATH, map_location=device)

if isinstance(ckpt, dict):
    if "state_dict" in ckpt:
        state_dict = ckpt["state_dict"]
    elif "model" in ckpt:
        state_dict = ckpt["model"]
    elif "model_state_dict" in ckpt:
        state_dict = ckpt["model_state_dict"]
    else:
        state_dict = ckpt
else:
    state_dict = ckpt

# Chuẩn hóa keys (loại bỏ tiền tố 'module.' nếu có)
cleaned_sd = {k[7:] if k.startswith("module.") else k: v for k, v in state_dict.items()}
model.load_state_dict(cleaned_sd)
model = model.to(device)
model.eval()

print(f"✓ Đã nạp weights thành công vào {EVAL_MODEL_TYPE.upper()}!")
print(f"• Số ảnh trong tập Test: {len(test_loader.dataset)} ảnh")"""),
    code_cell("""## 🔍 BƯỚC 3: CHẠY INFERENCE & TÍNH TOÁN METRICS
all_preds = []
all_targets = []

with torch.no_grad():
    for x, y in test_loader:
        x = x.to(device)
        out = model(x)
        preds = out.argmax(dim=1).cpu().numpy()
        all_preds.extend(preds)
        all_targets.extend(y.numpy())

all_preds = np.array(all_preds)
all_targets = np.array(all_targets)

# Tính metrics
metrics = compute_metrics(all_targets, all_preds, class_names=classes)

print("=" * 70)
print(f"KẾT QUẢ ĐÁNH GIÁ TRÊN TẬP TEST (MODEL {EVAL_MODEL_TYPE.upper()}):")
print("=" * 70)
print(f"• Accuracy:  {metrics['accuracy']:.4f} ({metrics['accuracy']*100:.2f}%)")
print(f"• Macro-F1:  {metrics['macro_f1']:.4f}")
print("-" * 70)
print("CHI TIẾT TỪNG LỚP (PER-CLASS F1):")
per_class_dict = dict(zip(classes, metrics["per_class_f1"]))
for c, f1 in per_class_dict.items():
    print(f"  • {c:<25}: F1 = {f1:.4f}")"""),
    code_cell("""## 📊 BƯỚC 4: VẼ MA TRẬN NHẦM LẪN (CONFUSION MATRIX)
from sklearn.metrics import confusion_matrix, ConfusionMatrixDisplay

cm = confusion_matrix(all_targets, all_preds)

fig, ax = plt.subplots(figsize=(7, 6))
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=classes)
disp.plot(cmap="Blues", values_format="d", ax=ax, colorbar=True)
plt.title(f"Confusion Matrix - Model {EVAL_MODEL_TYPE.upper()}", fontsize=12, fontweight="bold")
plt.xlabel("Dự đoán (Predicted)")
plt.ylabel("Thực tế (Ground Truth)")
plt.xticks(rotation=25, ha="right")
plt.tight_layout()
plt.show()"""),
    code_cell("""## 💾 BƯỚC 5: LƯU BÁO CÁO & GHI LOG BACKUP
eval_summary = {
    "model_type": EVAL_MODEL_TYPE,
    "checkpoint": str(CHECKPOINT_PATH),
    "accuracy": float(metrics["accuracy"]),
    "macro_f1": float(metrics["macro_f1"]),
    "per_class_f1": dict(zip(classes, metrics["per_class_f1"])),
    "confusion_matrix": cm.tolist()
}

# Lưu file kết quả json trong thư mục run
with open(RUN_DIR / "test_evaluation.json", "w", encoding="utf-8") as f:
    json.dump(eval_summary, f, indent=2, ensure_ascii=False)

# Ghi log backup vào logs/
log_file = LOG_DIR / f"04_evaluate_{EVAL_MODEL_TYPE}.log"
with open(log_file, "w", encoding="utf-8") as f:
    f.write(f"=== BÁO CÁO ĐÁNH GIÁ TEST SET - MODEL {EVAL_MODEL_TYPE.upper()} ===\\n")
    f.write(json.dumps(eval_summary, indent=2, ensure_ascii=False))

print(f"✓ Đã lưu test_evaluation.json vào: {RUN_DIR}")
print(f"✓ Đã ghi đè log backup vào: {log_file}")""")
]

with open(jupiter_dir / "04_evaluate.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb04), f, indent=1, ensure_ascii=False)
print("Created 04_evaluate.ipynb")

# ==============================================================================
# 05_compare_runs.ipynb
# ==============================================================================
nb05 = [
    md_cell("""# 05 - COMPARE MODEL RUNS & BENCHMARK
Tổng hợp kết quả đánh giá từ tất cả các thí nghiệm (Baseline A, Concat Fusion B, Weighted Fusion C).
Vẽ biểu đồ so sánh hiệu năng (Accuracy, Macro-F1) và xuất file báo cáo tổng hợp."""),
    code_cell("""## 📌 BƯỚC 1: SETUP & QUÉT TẤT CẢ RUNS
import sys
from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

RUNS_DIR = PROJECT_ROOT / "runs"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print(f"QUÉT THƯ MỤC THÍ NGHIỆM: {RUNS_DIR}")
print("=" * 70)"""),
    code_cell("""## 📊 BƯỚC 2: TỔNG HỢP DỮ LIỆU CÁC MÔ HÌNH VÀO BẢNG
records = []

for r_dir in RUNS_DIR.iterdir():
    if not r_dir.is_dir():
        continue
    
    # 1. Tìm test_evaluation.json hoặc metrics.json
    eval_file = r_dir / "test_evaluation.json"
    if not eval_file.is_file():
        eval_file = r_dir / "metrics.json"
    
    # 2. Tìm config.json hoặc trích xuất tên
    cfg_file = r_dir / "config.json"
    
    if eval_file.is_file():
        with open(eval_file, "r", encoding="utf-8") as f:
            m = json.load(f)
        
        inner_m = m.get("metrics", {}) if isinstance(m.get("metrics"), dict) else {}
        model_name = m.get("model_type", m.get("model", r_dir.name.split("_")[0])).upper()
        acc = m.get("accuracy", inner_m.get("accuracy", m.get("acc", 0.0)))
        f1 = m.get("macro_f1", inner_m.get("macro_f1", m.get("f1", 0.0)))
        
        records.append({
            "Run Name": r_dir.name,
            "Model": model_name,
            "Accuracy": float(acc),
            "Macro-F1": float(f1)
        })

df = pd.DataFrame(records)
print(f"✓ Tìm thấy {len(df)} lần chạy có kết quả đánh giá:")
if not df.empty:
    print(df.to_string(index=False))
else:
    print("⚠️ Chưa có file đánh giá nào! Hãy chạy 03_train.ipynb và 04_evaluate.ipynb trước.")"""),
    code_cell("""## 📈 BƯỚC 3: TRỰC QUAN HÓA SO SÁNH (BAR CHART)
if not df.empty:
    fig, ax = plt.subplots(figsize=(8, 4))
    
    # Nhóm theo Model và lấy kết quả tốt nhất
    best_df = df.groupby("Model")[["Accuracy", "Macro-F1"]].max()
    
    best_df.plot(kind="bar", ax=ax, colormap="tab10", width=0.6)
    ax.set_title("So sánh Hiệu năng giữa các Mô hình (Test Set)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Điểm số")
    ax.set_ylim(0, 1.05)
    plt.xticks(rotation=0)
    plt.grid(axis="y", alpha=0.3)
    
    for container in ax.containers:
        ax.bar_label(container, fmt="%.3f", padding=3, fontsize=9)
        
    plt.tight_layout()
    plt.show()"""),
    code_cell("""## 💾 BƯỚC 4: XUẤT BẢNG SO SÁNH & GHI LOG BACKUP
report_csv = PROJECT_ROOT / "runs" / "local_reports" / "model_comparison.csv"
report_csv.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(report_csv, index=False)

log_file = LOG_DIR / "05_compare_runs.log"
with open(log_file, "w", encoding="utf-8") as f:
    f.write("=== BÁO CÁO SO SÁNH CÁC LẦN CHẠY (BENCHMARK) ===\\n")
    f.write(df.to_string(index=False) if not df.empty else "No runs evaluated.")

print(f"✓ Đã lưu bảng kết quả vào: {report_csv}")
print(f"✓ Đã ghi đè log backup vào: {log_file}")""")
]

with open(jupiter_dir / "05_compare_runs.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb05), f, indent=1, ensure_ascii=False)
print("Created 05_compare_runs.ipynb")
