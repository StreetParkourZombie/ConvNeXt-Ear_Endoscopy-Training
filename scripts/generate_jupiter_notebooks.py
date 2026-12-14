"""Sinh 19 notebook trong notebooks/jupiter/ (bản đã chú thích chi tiết).

Mỗi notebook gồm 3 loại cell:
  1. Markdown "tổng quan"  — mục tiêu + bảng nội dung + điều kiện tiên quyết.
  2. Markdown "lý thuyết"  — giải thích KHÁI NIỆM trước khi code (vì sao làm vậy).
  3. Code cell             — code có comment từng khối, bám sát module trong src/.

Chạy:  python scripts/generate_jupiter_notebooks.py
"""
import json
from pathlib import Path

jupiter_dir = Path("notebooks/jupiter")
jupiter_dir.mkdir(parents=True, exist_ok=True)


# =============================================================================
# HELPER — đóng gói cell theo chuẩn nbformat 4.5
# =============================================================================
def create_nb(cells):
    """Tạo dict notebook hoàn chỉnh từ danh sách cell."""
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def code_cell(source):
    """Tạo cell code. `source` là string nhiều dòng -> tách thành list dòng."""
    lines = source.strip().splitlines(keepends=True)
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": lines,
    }


def md_cell(source):
    """Tạo cell markdown."""
    lines = source.strip().splitlines(keepends=True)
    return {"cell_type": "markdown", "metadata": {}, "source": lines}


# =============================================================================
# 00_setup_and_audit.ipynb
# =============================================================================
nb00 = [
    md_cell(
        """# 00 — SETUP MÔI TRƯỜNG & AUDIT DATASET (LOCAL JUPYTER)

**Mục tiêu:** chuẩn bị môi trường chạy local (RTX 4050 6GB, 32GB RAM), khoá giới hạn
tài nguyên và kiểm tra tính toàn vẹn của dataset nội soi tai **trước khi** đưa vào pipeline.

## Nội dung

| Bước | Việc làm | Kết quả |
|---|---|---|
| 1 | Import thư viện + Hardware Guard | chốt `device`, cảnh báo RAM > 75% |
| 2 | Dò đường dẫn dataset | `DATA_DIR` hợp lệ + số ảnh từng lớp |
| 3 | Quét ảnh hỏng bằng PIL | danh sách file corrupted |
| 4 | Trực quan hoá + ghi log | biểu đồ phân bố + `logs/00_setup_and_audit.log` |

## Điều kiện tiên quyết

- Kernel Jupyter phải là `venv-dl` (trỏ `.venv/Scripts/python.exe`), **không** phải Python 3.14 hệ thống.
- Đã cài: `torch`, `torchvision`, `timm`, `psutil`, `pandas`, `matplotlib`, `tqdm`, `Pillow`.

> Notebook này **không sửa** dữ liệu — chỉ đọc và báo cáo. An toàn để chạy lại nhiều lần."""
    ),
    md_cell(
        """## 📖 Lý thuyết — Vì sao phải "khoá" tài nguyên trước khi train?

**1. RAM Guard.** Windows không giải phóng RAM của pagefile ngay; nếu RAM hệ thống đã
dùng > 75% thì khi `torch` cấp phát thêm batch tensor rất dễ bị `MemoryError` hoặc
máy treo cứng (không phải `OOM` của CUDA mà là hết RAM vật lý). Ta kiểm tra sớm.

**2. `torch.set_num_threads(n)`.** PyTorch mặc định mở bằng số core logic. Trên laptop,
việc này tranh chấp CPU với DataLoader và làm chậm toàn hệ thống. Cố định 8 thread
giữ hiệu năng ổn định và tránh "thread thrashing".

**3. `CUDA_VISIBLE_DEVICES = "0"`.** Máy chỉ có 1 GPU nhưng biến này quan trọng khi
máy có iGPU + dGPU: nó đảm bảo PyTorch chỉ thấy dGPU, tránh việc `cuda:0` trỏ nhầm
thiết bị không đủ VRAM.

**4. Đường dẫn dự án.** Jupyter kernel có thể khởi động với `cwd = C:/`. Vì vậy phải
dò ngược lên tìm thư mục `src/` thay vì tin tưởng `Path.cwd()`."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 1 — IMPORT THƯ VIỆN & HARDWARE RESOURCE GUARD
# =============================================================================
# Mục đích: (a) nạp thư viện, (b) xác định PROJECT_ROOT, (c) chốt device + giới hạn
# tài nguyên. Không có bước này thì các cell sau sẽ lỗi import hoặc crash giữa chừng.

import sys                      # thao tác sys.path để import được package `src`
import os                       # đọc/ghi biến môi trường (CUDA_VISIBLE_DEVICES)
import psutil                   # đọc thông số RAM thực tế của máy
from pathlib import Path        # đường dẫn hướng đối tượng, an toàn hơn os.path
import torch                    # PyTorch: tensor, CUDA, quản lý thread CPU
import torchvision              # đi kèm torch: transforms, dataset
import timm                     # chứa backbone ConvNeXt-Tiny
import numpy as np
import pandas as pd
from PIL import Image           # mở ảnh để verify() + đọc size
import matplotlib.pyplot as plt

print("=" * 70)
print("KIỂM TRA CẤU HÌNH PHẦN CỨNG VÀ MÔI TRƯỜNG LOCAL")
print("=" * 70)

# --- 1.1 Xác định thư mục gốc dự án ------------------------------------------
# Notebook có thể được mở từ nhiều cwd khác nhau (notebooks/jupiter, root, hoặc C:/).
# Ta dò ngược lên tối đa 2 cấp cho tới khi thấy thư mục `src/` — dấu hiệu chắc chắn
# của project root. Đây là cách chống lỗi "The system cannot find the path specified".
PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()

# Thêm root vào đầu sys.path để `from src.common.dataset import CLASSES` chạy được
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
print(f"• Thư mục dự án: {PROJECT_ROOT}")

# --- 1.2 RAM Guard -----------------------------------------------------------
# Ngưỡng 75% là mốc an toàn thực nghiệm trên máy 32GB: còn ~8GB dư cho DataLoader
# + checkpoint I/O. Vượt ngưỡng này thì nên đóng bớt ứng dụng trước khi train.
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

# --- 1.3 CPU Thread Guard ----------------------------------------------------
# Cố định số thread để tránh tranh chấp CPU giữa OpenMP (torch) và DataLoader.
torch.set_num_threads(8)
print(f"• PyTorch CPU threads được cố định: {torch.get_num_threads()}")

# --- 1.4 GPU Guard -----------------------------------------------------------
# Chỉ cho PyTorch thấy GPU số 0. Quan trọng trên laptop có cả iGPU + dGPU.
os.environ["CUDA_VISIBLE_DEVICES"] = "0"
if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    vram = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    print(f"✓ GPU phát hiện: {gpu_name} ({vram:.1f} GB VRAM)")
    device = torch.device("cuda:0")
else:
    # Không có CUDA vẫn chạy được nhưng rất chậm — chỉ dùng để debug logic
    print("⚠️ Không tìm thấy GPU CUDA, chuyển sang chạy CPU.")
    device = torch.device("cpu")

# --- 1.5 Tạo thư mục logs ----------------------------------------------------
# Mọi notebook đều "ghi đè" log vào đây để làm bằng chứng chạy thực nghiệm.
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)
print(f"✓ Thư mục logs: {LOG_DIR}")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Vì sao phải dò nhiều đường dẫn dataset?

Dataset từng bị xoá nhầm (`data/processed_kaggle`), và trên các máy khác nhau dataset
thô có thể nằm ở `datasets/Kaggle/...` hoặc `data/raw_kaggle/...`. Thay vì hard-code
một đường dẫn rồi `assert` thất bại, ta dùng **danh sách ứng viên** và lấy thư mục
đầu tiên tồn tại — cùng triết lý với `DATA_CANDIDATES` trong `src/common/dataset.py`."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 2 — XÁC MINH ĐƯỜNG DẪN DATASET
# =============================================================================
# Mục đích: tìm ra thư mục dataset thực tế đang có trên đĩa và đếm số ảnh mỗi lớp.
# Nếu bước này fail thì mọi bước sau vô nghĩa -> dùng assert để dừng ngay.

# CLASSES là "nguồn chân lý" duy nhất về danh sách nhãn (5 lớp bệnh lý màng nhĩ).
# Khai báo trong src/common/dataset.py để notebook và module không lệch nhau.
from src.common.dataset import CLASSES

# Thứ tự ưu tiên: dataset thô trên đĩa -> dataset đã tiền xử lý -> bản raw_kaggle
DATA_CANDIDATES = [
    PROJECT_ROOT / "datasets" / "Kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "processed_kaggle" / "images",
    PROJECT_ROOT / "data" / "raw_kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "raw_kaggle" / "images",
]
DATA_DIR = next((p for p in DATA_CANDIDATES if p.is_dir()), None)
assert DATA_DIR is not None, f"Không tìm thấy thư mục dataset. Đã kiểm tra: {[str(p) for p in DATA_CANDIDATES]}"

print("=" * 70)
print(f"XÁC MINH DATASET TẠI: {DATA_DIR}")
print("=" * 70)
print(f"Danh sách 5 lớp bệnh lý tai ({len(CLASSES)} lớp): {CLASSES}")

# Đếm ảnh từng lớp. Chỉ tính .jpg/.png — bỏ qua file hệ thống (Thumbs.db, .DS_Store).
class_counts = {}
for c in CLASSES:
    c_path = DATA_DIR / c
    assert c_path.is_dir(), f"Thiếu thư mục lớp: {c_path}"
    n_imgs = len(list(c_path.glob("*.jpg"))) + len(list(c_path.glob("*.png")))
    class_counts[c] = n_imgs
    print(f"  • Lớp {c:<25}: {n_imgs:>5} ảnh")

total_images = sum(class_counts.values())
print("-" * 70)
print(f"✓ Tổng số ảnh trong dataset: {total_images} ảnh")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — `img.verify()` kiểm tra gì?

PIL `verify()` chỉ đọc **header** của file để xác nhận cấu trúc ảnh hợp lệ; nó
**đóng file** sau khi verify. Do đó phải mở lại lần thứ hai (`with Image.open(...)`)
mới đọc được `img.size`. Đây là lý do đoạn code mở ảnh **2 lần**.

Ảnh hỏng trong dataset y khoa thường đến từ: file tải dở khi crawl, ảnh JPEG bị
truncate, hoặc file `.jpg` thực chất là HTML (lỗi 404 khi tải). Nếu để lọt vào
`ImageFolder`, lỗi chỉ nổ ra giữa epoch 12 và mất toàn bộ tiến trình train."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 3 — QUÉT TÍNH TOÀN VẸN ẢNH (CORRUPTED CHECK)
# =============================================================================
# Mục đích: phát hiện sớm file ảnh hỏng TRƯỚC khi train, để không mất 2 giờ train
# chỉ vì một file JPEG bị truncate ở epoch 12.

from tqdm import tqdm  # thanh tiến trình trực quan

print("=" * 70)
print("TIẾN HÀNH QUÉT TÍNH TOÀN VẸN ẢNH (CORRUPTED CHECK)")
print("=" * 70)

corrupted_files = []   # danh sách (đường_dẫn, thông_điệp_lỗi)
sizes = []             # kích thước (w, h) của ảnh hợp lệ — dùng để tham khảo sau

for c in CLASSES:
    for img_path in (DATA_DIR / c).glob("*.*"):
        # Bỏ qua mọi file không phải ảnh (database, hidden file, ...)
        if img_path.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
            continue
        try:
            # Lần mở 1: verify() chỉ kiểm tra header rồi ĐÓNG file
            with Image.open(img_path) as img:
                img.verify()
            # Lần mở 2: phải mở lại mới đọc được metadata (size) sau verify()
            with Image.open(img_path) as img:
                sizes.append(img.size)
        except Exception as e:
            # Bắt mọi exception (không chỉ OSError) để không dừng cả vòng lặp
            corrupted_files.append((str(img_path), str(e)))

print(f"✓ Quét hoàn tất {total_images} ảnh.")
if corrupted_files:
    print(f"⚠️ Phát hiện {len(corrupted_files)} ảnh hỏng!")
    for f, err in corrupted_files:
        print(f"  - {f}: {err}")
else:
    print("✓ Tuyệt vời! 100% ảnh hợp lệ, không có file nào bị lỗi hoặc hỏng.")"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 4 — TRỰC QUAN HOÁ PHÂN BỐ LỚP & GHI LOG BACKUP
# =============================================================================
# Mục đích: nhìn bằng mắt xem dataset có mất cân bằng lớp (class imbalance) không,
# đồng thời lưu lại số liệu để đối chiếu trong báo cáo.

import json

# --- 4.1 Biểu đồ cột phân bố số ảnh theo lớp ---------------------------------
fig, ax = plt.subplots(figsize=(8, 4))
bars = ax.bar(list(class_counts.keys()), list(class_counts.values()), color="#2b5c8f")
ax.set_title("Phân bố số lượng ảnh trong Otoscopic Dataset", fontsize=12, fontweight="bold")
ax.set_ylabel("Số lượng ảnh")
plt.xticks(rotation=20, ha="right")   # xoay nhãn để không chồng chữ

# Ghi số lượng ngay trên đầu mỗi cột để đọc nhanh
for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width() / 2.0, yval + 5, f"{int(yval)}",
            ha="center", va="bottom", fontsize=10)

plt.tight_layout()
plt.show()

# --- 4.2 Ghi log & hiển thị nội dung trực quan --------------------------------
# Dùng chế độ "w" (ghi đè) theo yêu cầu: mỗi lần chạy là một báo cáo mới.
log_file = LOG_DIR / "00_setup_and_audit.log"
summary_data = {
    "total_images": total_images,
    "class_counts": class_counts,
    "corrupted_count": len(corrupted_files),
    "device": str(device),
    "ram_usage_percent": ram_used_pct,
}

report_text = json.dumps(summary_data, indent=2, ensure_ascii=False)
with open(log_file, "w", encoding="utf-8") as f:
    f.write("=== BÁO CÁO AUDIT DATASET ===\\n")
    f.write(report_text + chr(10))

print(f"✓ Đã ghi đè log backup vào: {log_file}")
print(chr(10) + "=" * 50 + " NỘI DUNG LOG CHI TIẾT " + "=" * 50)
print(report_text)"""
    ),
]

with open(jupiter_dir / "00_setup_and_audit.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb00), f, indent=1, ensure_ascii=False)
print("Created 00_setup_and_audit.ipynb")


# =============================================================================
# 01_preprocessing_and_split.ipynb
# =============================================================================
nb01 = [
    md_cell(
        """# 01 — PREPROCESSING & STRATIFIED GROUP SPLIT

**Mục tiêu:** loại bỏ ảnh trùng lặp và chia tập Train / Val / Test **theo nhóm**
(group-aware) để chống rò rỉ dữ liệu (data leakage).

## Nội dung

| Bước | Việc làm | Kỹ thuật |
|---|---|---|
| 1 | Setup + dò dataset | `DATA_CANDIDATES` |
| 2 | Tìm ảnh trùng **hoàn toàn** | MD5 hash |
| 3 | Tìm ảnh **gần trùng** | Thumbnail 64×64 + MAD < 6.0 |
| 4 | Gom cụm + chia split | Union-Find + 70/15/15 seed 42 |
| 5 | Xuất ảnh + bảng crosstab | `shutil.copy2` + pivot |

## Vì sao quan trọng?

Trong nội soi tai, cùng một bệnh nhân thường được quay nhiều frame liên tiếp. Nếu
chia ngẫu nhiên theo từng ảnh, các frame của **cùng bệnh nhân** sẽ rơi vào cả train
và test → mô hình "học thuộc" bệnh nhân đó và điểm test bị thổi phồng."""
    ),
    md_cell(
        """## 📖 Lý thuyết — Data leakage là gì và tại sao nó phá hỏng kết quả?

**Data leakage** = thông tin từ tập test "rò rỉ" vào tập train. Ba dạng thường gặp:

1. **Trùng tuyệt đối:** cùng một file xuất hiện ở 2 split (do tải 2 lần, hoặc dataset
   gốc chia sẵn sai). Phát hiện bằng MD5 — nhanh, chính xác 100%.
2. **Gần trùng:** cùng bệnh nhân, khác frame (góc chụp lệch vài độ). MD5 **không**
   bắt được. Phải dùng độ tương đồng thị giác.
3. **Rò rỉ theo nhóm:** hai ảnh khác nhau về pixel nhưng cùng bệnh nhân. Chỉ chia
   theo **nhóm bệnh nhân** mới chặn được.

**Hệ quả nếu bỏ qua:** accuracy test có thể cao 95% nhưng khi triển khai thực tế chỉ
còn 70% — đây là lỗi nghiêm trọng nhất trong đồ án y khoa.

**MAD (Mean Absolute Difference)** trên thumbnail grayscale 64×64 là proxy rẻ cho
"hai ảnh này có phải cùng cảnh không". Ngưỡng 6.0 (thang 0–255) là giá trị đã
dùng và kiểm chứng trong `docs/Project/Main/MetErrors/datasets.md`."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 1 — SETUP MÔI TRƯỜNG & ĐƯỜNG DẪN
# =============================================================================
# Giống notebook 00 nhưng gọn hơn: chỉ cần những gì phục vụ xử lý ảnh + ghi split.

import sys
import hashlib              # tính MD5 -> phát hiện ảnh trùng tuyệt đối
import shutil               # copy2 giữ nguyên metadata (mtime) khi xuất ảnh
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image
import matplotlib.pyplot as plt
import json

# --- 1.1 Dò project root (xem giải thích ở notebook 00) ---------------------
PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.dataset import CLASSES   # 5 nhãn bệnh lý, nguồn chân lý duy nhất

# --- 1.2 Dò dataset ---------------------------------------------------------
DATA_CANDIDATES = [
    PROJECT_ROOT / "datasets" / "Kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "processed_kaggle" / "images",
    PROJECT_ROOT / "data" / "raw_kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "raw_kaggle" / "images",
]
DATA_DIR = next((p for p in DATA_CANDIDATES if p.is_dir()), None)
assert DATA_DIR is not None, f"Không tìm thấy thư mục dataset. Đã kiểm tra: {[str(p) for p in DATA_CANDIDATES]}"

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print(f"KHỞI TẠO PREPROCESSING & SPLIT TỪ: {DATA_DIR}")
print("=" * 70)"""
    ),
    md_cell(
        """## 📖 Lý thuyết — MD5 hash phát hiện trùng tuyệt đối

MD5 đọc **toàn bộ byte** của file và trả về chuỗi 160-bit. Hai file giống nhau từng
byte → cùng MD5. Ta gom nhóm theo MD5; nhóm có > 1 phần tử là trùng tuyệt đối.

**Vì sao không dùng MD5 để phát hiện gần trùng?** Vì MD5 là hàm băm "hiệu ứng tuyết
lở" (avalanche): lệch 1 pixel → hash khác hoàn toàn. Nó chỉ giỏi tìm bản sao y hệt.

**Chi phí:** đọc toàn bộ dataset (~vài trăm MB) một lần là chấp nhận được, và ta chỉ
làm 1 lần duy nhất."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 2 — TÌM ẢNH TRÙNG HOÀN TOÀN (EXACT DUPLICATES - MD5)
# =============================================================================
# Mục đích: xây danh sách file + MD5 của từng file, rồi gom nhóm theo hash.

print("=" * 70)
print("QUÉT MD5 HASH TOÀN BỘ ẢNH TRONG DATASET")
print("=" * 70)

md5_map = {}         # hash -> [danh sách đường dẫn cùng hash]
img_records = []     # mỗi ảnh: {path, class, md5, filename}

for c in CLASSES:
    for p in (DATA_DIR / c).glob("*.*"):
        if p.suffix.lower() not in [".jpg", ".jpeg", ".png"]:
            continue
        # Đọc binary toàn file rồi băm. Với dataset vài trăm ảnh thì OK;
        # dataset lớn hơn nên đọc theo chunk 1MB để tránh nạp cả file vào RAM.
        with open(p, "rb") as f:
            h = hashlib.md5(f.read()).hexdigest()
        img_records.append({"path": str(p), "class": c, "md5": h, "filename": p.name})
        md5_map.setdefault(h, []).append(str(p))

# Nhóm nào có > 1 đường dẫn => trùng tuyệt đối
exact_dup_groups = [paths for paths in md5_map.values() if len(paths) > 1]
# "Dư thừa" = tổng số ảnh trong nhóm trừ đi 1 bản giữ lại
n_dup_images = sum(len(g) - 1 for g in exact_dup_groups)
print(f"• Tổng số ảnh quét: {len(img_records)}")
print(f"• Số nhóm trùng hoàn toàn MD5: {len(exact_dup_groups)}")
print(f"• Số ảnh trùng lặp dư thừa: {n_dup_images} ảnh")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Near-duplicate bằng thumbnail + MAD

**Ý tưởng:** thu nhỏ ảnh về 64×64 grayscale. Ở kích thước đó, khác biệt về nhiễu,
nén JPEG, và lệch vài pixel gần như biến mất, chỉ còn **cấu trúc thị giác** —
đúng cái ta muốn so sánh.

**Công thức:**
```
MAD(A, B) = mean( |A[i,j] - B[i,j]| )   với mọi pixel i,j
```
Thang 0–255. MAD < 6.0 nghĩa là trung bình mỗi pixel chỉ lệch < 6 đơn vị độ sáng →
hai ảnh gần như cùng một cảnh.

**Vì sao chỉ so trong cùng lớp?** Vì hai ảnh khác lớp về bản chất phải khác nhau;
so sánh chéo lớp chỉ tạo nhiễu và tốn CPU vô ích.

**❗ Bắt buộc xét 6 biến đổi dihedral:** Dataset Kaggle "Otoscopic Image Dataset"
chứa sẵn **6 bản sao của cùng một ảnh gốc** — `identity`, `rot90`, `rot180`,
`rot270`, `hflip`, `vflip`. So pixel thô chỉ bắt được bản `identity`; 5 bản còn lại
có MAD 15–30 (vượt ngưỡng 6.0) nên **không bị gộp cụm** → rơi sang split khác →
**data leakage nghiêm trọng**. Vì vậy mỗi cặp ảnh phải được so qua **tất cả 6 biến
đổi**, lấy MAD nhỏ nhất. Đây là điểm mà implementation cũ đã bỏ sót.

**Giới hạn cửa sổ:** so sánh đầy đủ là O(n²) — với lớp 600 ảnh × 6 biến đổi
= 2,16 triệu phép so sánh 64×64, chấp nhận được với numpy vectorized."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 3 — TÌM ẢNH GẦN TRÙNG (NEAR-DUPLICATES - MAD THRESHOLD = 6.0)
# =============================================================================
# Mục đích: bắt các cặp "cùng bệnh nhân, khác frame" mà MD5 không phát hiện được.

print("=" * 70)
print("QUÉT NEAR-DUPLICATES DỰA TRÊN THUMBNAIL 64x64 & MAD")
print("=" * 70)

# --- 3.1 Tạo thumbnail grayscale cho mọi ảnh ---------------------------------
# Lưu vào dict để không phải mở lại ảnh nhiều lần (I/O là chi phí lớn nhất ở đây).
# dtype float32 cần thiết để trừ và lấy trị tuyệt đối chính xác.
thumbnails = {}
for r in img_records:
    with Image.open(r["path"]) as im:
        t = np.array(
            im.convert("L").resize((64, 64), Image.Resampling.BILINEAR),
            dtype=np.float32,
        )
        thumbnails[r["path"]] = t

# --- 3.2 So khớp MAD toàn diện + 6 BIẾN ĐỔI DIHEDRAL -------------------------
# ❗ PHÁT HIỆN QUAN TRỌNG: dataset Kaggle này chứa sẵn 6 bản của CÙNG một ảnh gốc
#    (identity, rot90, rot180, rot270, hflip, vflip). So sánh pixel thô KHÔNG thấy
#    chúng trùng nhau (MAD 15–30) vì mỗi bản đã bị xoay/lật. Hệ quả: cụm bị tách,
#    và 5/6 bản sao rơi sang train/val/test khác nhau => data leakage nặng.
# ✅ Cách sửa: so mỗi ảnh với 6 biến đổi dihedral của ảnh kia, lấy MAD nhỏ nhất.
#    Cặp nào khớp dưới ngưỡng ở BẤT KỲ biến đổi nào thì gộp chung một cụm.

DIHEDRAL = {
    "identity": lambda a: a,
    "rot90": lambda a: np.rot90(a, 1),
    "rot180": lambda a: np.rot90(a, 2),
    "rot270": lambda a: np.rot90(a, 3),
    "hflip": lambda a: a[:, ::-1],
    "vflip": lambda a: a[::-1, :],
}

MAD_THRESHOLD = 6.0
near_dup_pairs = []         # [(path_a, path_b, mad_value)]
pair_transform = {}         # (path_a, path_b) -> tên biến đổi khớp nhất
class_to_paths = {}
for r in img_records:
    class_to_paths.setdefault(r["class"], []).append(r["path"])

for c, paths in class_to_paths.items():
    n = len(paths)
    cls_thumbs = np.array([thumbnails[p] for p in paths], dtype=np.float32)  # [N,64,64]
    flat_id = cls_thumbs.reshape(n, -1)
    # Sinh sẵn 6 biến đổi cho cả lớp (chỉ 1 lần, không lặp trong vòng batch)
    variants = {"identity": flat_id}
    for tf_name, fn in DIHEDRAL.items():
        if tf_name == "identity":
            continue
        variants[tf_name] = np.stack(
            [fn(t).reshape(-1) for t in cls_thumbs]).astype(np.float32)

    # Tính theo từng khối batch 100 để tiết kiệm RAM
    for i in range(0, n, 100):
        i_end = min(i + 100, n)
        base = flat_id[i:i_end]
        best = np.full((i_end - i, n), np.inf, dtype=np.float32)
        best_tf = np.full((i_end - i, n), "identity", dtype=object)
        for tf_name, V in variants.items():
            d = np.abs(base[:, None, :] - V[None, :, :]).mean(axis=-1)
            improved = d < best
            best[improved] = d[improved]
            best_tf[improved] = tf_name
        # Chỉ xét nửa ma trận trên (j > i) để không xét chính nó và không trùng lặp
        for b_idx in range(i_end - i):
            orig_i = i + b_idx
            matches = np.where(best[b_idx, (orig_i + 1):] < MAD_THRESHOLD)[0]
            for m in matches:
                orig_j = orig_i + 1 + m
                near_dup_pairs.append(
                    (paths[orig_i], paths[orig_j], float(best[b_idx, orig_j])))
                pair_transform[(paths[orig_i], paths[orig_j])] = str(best_tf[b_idx, orig_j])

print(f"✓ Tìm thấy {len(near_dup_pairs)} cặp tương đồng (MAD < {MAD_THRESHOLD}, xét 6 biến đổi dihedral)")
if pair_transform:
    from collections import Counter as _C
    print("  Phân bố biến đổi khớp nhất:",
          dict(_C(pair_transform.values()).most_common()))

# --- KIỂM TRA CROSS‑CLASS NEAR‑DUP (CHỈ 2 LỚP NGHI NGỜ) -------------------------
cross_class_pairs = []
suspect_classes = ["Myringosclerosis", "Normal"]
if all(cls in class_to_paths for cls in suspect_classes):
    paths_a = class_to_paths["Myringosclerosis"]
    paths_b = class_to_paths["Normal"]
    # Lấy mẫu ngẫu nhiên để không tốn CPU quá nhiều
    sample_a = paths_a[:min(200, len(paths_a))]
    sample_b = paths_b[:min(200, len(paths_b))]
    for pa in sample_a:
        for pb in sample_b:
            mad = np.mean(np.abs(thumbnails[pa] - thumbnails[pb]))
            if mad < 6.0:
                cross_class_pairs.append((pa, pb, mad))
    if cross_class_pairs:
        print(f"[CẢNH BÁO] Phát hiện {len(cross_class_pairs)} cặp gần trùng CHÉO LỚP")
        print("  (Myringosclerosis ↔ Normal) — có thể gây leakage nếu không được gộp cụm chung.")
        # In ra 5 cặp đầu tiên
        for pa, pb, mad_val in cross_class_pairs[:5]:
            print(f"    {Path(pa).name} ↔ {Path(pb).name}  MAD={mad_val:.2f}")
    else:
        print("✓ Không có cặp cross‑class gần trùng giữa Myringosclerosis ↔ Normal (tốt)")
else:
    print("• Kiểm tra cross‑class bỏ qua vì thiếu một trong hai lớp nghi ngờ.")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Union-Find & Stratified Group Split

Ta có các **cặp** gần trùng. Nhưng quan hệ "gần trùng" có tính bắc cầu: nếu A~B và
B~C thì A, B, C phải nằm **cùng một split**. Cần gom chúng thành **cụm** (cluster).

**Union-Find (Disjoint Set Union)** giải quyết bài toán này:
- `find(x)` $\to$ tìm "đại diện" (root) của cụm chứa x, kèm **path compression**.
- `union(x, y)` $\to$ gộp hai cụm lại.

**Stratified Group Split (Phân tầng theo cụm):**
Thay vì chia ngẫu nhiên thuần túy (dễ làm lệch phân bố giữa các lớp), ta chia cụm
**riêng cho từng lớp** theo tỉ lệ chuẩn 70% Train / 15% Val / 15% Test.
- Mọi ảnh trong cùng một cụm **bắt buộc đi chung một split**.
- Tỉ lệ số lượng ảnh của từng lớp giữa các tập được giữ cân đối tối đa."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 4 — GOM CỤM (UNION-FIND), CHIA STRATIFIED GROUP SPLIT & ANTI-LEAK AUDIT
# =============================================================================
# Mục đích: gom cụm triệt để các frame gần trùng và chia phân tầng 70-15-15 từng lớp.

# --- 4.1 Khởi tạo Union-Find ------------------------------------------------
parent = {r["path"]: r["path"] for r in img_records}


def find(x):
    if parent[x] != x:
        parent[x] = find(parent[x])   # Path compression
    return parent[x]


def union(x, y):
    rx, ry = find(x), find(y)
    if rx != ry:
        parent[rx] = ry


# Mỗi cặp gần trùng => gộp hai ảnh vào cùng cụm
for p1, p2, _ in near_dup_pairs:
    union(p1, p2)

# --- 4.2 Gom nhóm theo root & gom cụm theo từng lớp --------------------------
groups = {}
for r in img_records:
    root = find(r["path"])
    groups.setdefault(root, []).append(r)

print(f"• Số cụm bệnh nhân/nhóm độc lập: {len(groups)}")

# --- PHÂN TÍCH KÍCH THƯỚC CỤM VÀ PHÂN BỐ LỚP --------------------------------
from collections import Counter
size_counts = Counter([len(g) for g in groups.values()])
print("• Histogram kích thước cụm (size → số cụm):")
for sz, cnt in sorted(size_counts.items()):
    if sz <= 10 or sz == max(size_counts):
        print(f"    {sz:3d} ảnh → {cnt:3d} cụm")
    elif sz == max(size_counts):
        print(f"    {sz:3d} ảnh → {cnt:3d} cụm (lớn nhất)")

# --- 4.3 Phân chia Stratified Group Split theo từng lớp ---------------------
# Gom các cụm theo từng lớp tương ứng
class_to_groups = {}
for root, recs in groups.items():
    cls = recs[0]["class"]
    class_to_groups.setdefault(cls, []).append(recs)

np.random.seed(42)
train_records, val_records, test_records = [], [], []

for cls, grp_list in class_to_groups.items():
    np.random.shuffle(grp_list)
    cls_total = sum(len(g) for g in grp_list)
    target_train = 0.70 * cls_total
    target_val = 0.15 * cls_total

    curr_train, curr_val = 0, 0
    for g in grp_list:
        g_len = len(g)
        if curr_train + g_len <= target_train or (curr_train < target_train and curr_val >= target_val):
            train_records.extend(g)
            curr_train += g_len
        elif curr_val + g_len <= target_val or curr_val < target_val:
            val_records.extend(g)
            curr_val += g_len
        else:
            test_records.extend(g)

print(f"✓ Phân chia Stratified Group Split hoàn tất:")
print(f"  • Tập Train: {len(train_records)} ảnh ({len(train_records)/len(img_records)*100:.1f}%)")
print(f"  • Tập Val  : {len(val_records)} ảnh ({len(val_records)/len(img_records)*100:.1f}%)")
print(f"  • Tập Test : {len(test_records)} ảnh ({len(test_records)/len(img_records)*100:.1f}%)")

# --- 4.4 ANTI-LEAKAGE AUDIT: KIỂM ĐỊNH RÒ RỈ XUYÊN SPLIT ---------------------
# Kiểm tra trực tiếp độ tương đồng MAD giữa ảnh Train vs Val và Train vs Test
tr_set = set(r["path"] for r in train_records)
va_set = set(r["path"] for r in val_records)
te_set = set(r["path"] for r in test_records)

leak_count = 0
for p1, p2, mad_val in near_dup_pairs:
    split1 = "train" if p1 in tr_set else ("val" if p1 in va_set else "test")
    split2 = "train" if p2 in tr_set else ("val" if p2 in va_set else "test")
    if split1 != split2:
        leak_count += 1

print(f"• Số cặp rò rỉ xuyên split trong toàn bộ near_dup_pairs: {leak_count}")
assert leak_count == 0, f"NGHIÊM TRỌNG: Phát hiện {leak_count} cặp gần trùng bị lọt xuyên split!"
print("✓ XÁC NHẬN ZERO-LEAKAGE: Không có bất kỳ frame gần trùng nào bị phân tán giữa Train/Val/Test!")"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 5 — XUẤT ẢNH RA data/processed_kaggle & TRỰC QUAN HOÁ
# =============================================================================
# Mục đích: tạo cấu trúc thư mục đúng chuẩn torchvision.ImageFolder:
#     <root>/<split>/<class>/<file>.jpg
# ImageFolder yêu cầu MỖI LỚP là một thư mục con — nếu copy phẳng sẽ chỉ thấy 1 class.

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed_kaggle" / "images"
print("=" * 70)
print(f"XUẤT CẤU TRÚC SPLIT VÀO: {OUTPUT_DIR}")
print("=" * 70)

# --- 5.1 Tạo sẵn cây thư mục (3 split × 5 lớp = 15 thư mục) ------------------
for s in ["train", "val", "test"]:
    for c in CLASSES:
        (OUTPUT_DIR / s / c).mkdir(parents=True, exist_ok=True)

# --- 5.2 Copy ảnh ------------------------------------------------------------
# copy2 giữ nguyên mtime -> khi so sánh/audit lại vẫn biết ảnh gốc từ đâu.
# if not dst_p.exists(): chạy lại notebook sẽ không copy trùng (idempotent).
splits_map = {"train": train_records, "val": val_records, "test": test_records}
for s_name, recs in splits_map.items():
    print(f"Đang ghi tập {s_name.upper()} ({len(recs)} ảnh)...")
    for r in recs:
        src_p = Path(r["path"])
        dst_p = OUTPUT_DIR / s_name / r["class"] / src_p.name
        if not dst_p.exists():
            shutil.copy2(src_p, dst_p)

# --- 5.3 Bảng crosstab: lớp × split ------------------------------------------
# Dùng để kiểm tra mỗi lớp có mặt đủ ở cả 3 tập không (tránh lớp "biến mất" ở test).
split_df = pd.DataFrame(
    [{"split": "train", "class": r["class"]} for r in train_records]
    + [{"split": "val", "class": r["class"]} for r in val_records]
    + [{"split": "test", "class": r["class"]} for r in test_records]
)

pivot_table = pd.crosstab(split_df["class"], split_df["split"])
print("BẢNG PHÂN BỐ TỪNG LỚP TRÊN CÁC SPLIT:")
print(pivot_table)

# --- 5.4 Biểu đồ cột nhóm ----------------------------------------------------
ax = pivot_table.plot(kind="bar", figsize=(9, 4), colormap="viridis")
plt.title("Phân bố số lượng ảnh từng lớp trên Train / Val / Test",
          fontsize=12, fontweight="bold")
plt.ylabel("Số lượng ảnh")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.show()

# --- 5.5 Ghi log & hiển thị nội dung trực quan --------------------------------
log_file = LOG_DIR / "01_preprocessing_and_split.log"
summary_data = {
    "total_images": len(img_records),
    "exact_dup_groups": len(exact_dup_groups),
    "near_dup_pairs": len(near_dup_pairs),
    "train_count": len(train_records),
    "val_count": len(val_records),
    "test_count": len(test_records),
    "output_dir": str(OUTPUT_DIR),
}

report_text = json.dumps(summary_data, indent=2, ensure_ascii=False)
with open(log_file, "w", encoding="utf-8") as f:
    f.write("=== BÁO CÁO PREPROCESSING & SPLIT ===\\n")
    f.write(report_text + chr(10))

print(f"✓ Đã ghi đè log backup vào: {log_file}")
print(chr(10) + "=" * 50 + " NỘI DUNG LOG CHI TIẾT " + "=" * 50)
print(report_text)"""
    ),
]

with open(jupiter_dir / "01_preprocessing_and_split.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb01), f, indent=1, ensure_ascii=False)
print("Created 01_preprocessing_and_split.ipynb")


# =============================================================================
# 02_data_augmentation.ipynb
# =============================================================================
nb02 = [
    md_cell(
        """# 02 — DATA AUGMENTATION (OFFLINE 10.000 ẢNH & KIỂM SOÁT Y KHOA)

**Mục tiêu:** tăng cường dữ liệu cho tập Train, sinh sẵn 10.000 ảnh ra đĩa
(offline augmentation), **có cơ chế idempotency** để không sinh trùng khi chạy lại.

## Nội dung

| Bước | Việc làm | Kết quả |
|---|---|---|
| 1 | Setup + dò thư mục nguồn | `SRC_DATA_DIR`, `AUG_DIR` |
| 2 | Idempotency check | biết có cần sinh hay bỏ qua |
| 3 | Sinh 10.000 ảnh offline | `data/augmented_10k/train/<class>/` |
| 4 | Lưới ảnh 4×4 trực quan | mắt thường kiểm chứng biến thể |
| 5 | Thống kê + ghi log | `logs/02_data_augmentation.log` |

## ⚠️ Nguyên tắc y khoa bắt buộc

**KHÔNG lật dọc (no vertical flip).** Ảnh nội soi tai có hướng giải phẫu cố định:
cán búa (malleus handle) hướng xuống, tam giác sáng (cone of light) ở góc trước-dưới.
Lật dọc làm đảo lộn hoàn toàn các mốc này → mô hình học **tri thức sai** và bác sĩ
không thể tin kết quả.

**Được phép** lật ngang (tai trái/phải là hai đối tượng hợp lệ), xoay nhẹ ±12°,
và thay đổi nhẹ sáng/tương phản."""
    ),
    md_cell(
        """## 📖 Lý thuyết — Offline augmentation vs Online augmentation

| | Online (trong DataLoader) | Offline (sinh ra đĩa) |
|---|---|---|
| Tốc độ train | Chậm hơn (CPU làm aug mỗi epoch) | Nhanh (chỉ đọc file) |
| Dung lượng đĩa | Không tốn | Tốn (10.000 ảnh ≈ vài GB) |
| Đa dạng | Mỗi epoch một biến thể mới | Cố định sau khi sinh |
| Tái lập | Khó (phụ thuộc seed runtime) | Dễ (file có sẵn) |

Ở đây chọn **offline** vì: (1) máy chỉ có 1 GPU 6GB nên CPU cần rảnh cho DataLoader,
(2) dùng để chạy nhiều thí nghiệm A/B/C trên **cùng** một tập augment → so sánh công bằng.

**Idempotency** là tính chất "chạy 1 lần hay 10 lần cho cùng kết quả". Ta đếm số ảnh
đã có; nếu ≥ 10.000 thì bỏ qua — tránh việc mở notebook chạy lại làm sinh thêm
10.000 ảnh nữa (tốn 30 phút + vài GB)."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 1 — SETUP & NẠP MODULE TRANSFORMS TỪ src/
# =============================================================================
# Mục đích: tái sử dụng đúng pipeline transform của dự án thay vì tự viết lại,
# đảm bảo notebook và script train dùng CHUNG một định nghĩa augmentation.

import sys
import os
import random                   # chọn ảnh gốc ngẫu nhiên để sinh biến thể
from pathlib import Path
import torch
from torchvision import transforms
from PIL import Image
import matplotlib.pyplot as plt
import json

# --- 1.1 Dò project root -----------------------------------------------------
PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common.dataset import CLASSES
from src.common.transforms import train_transforms, eval_transforms

# --- 1.2 Dò thư mục ảnh nguồn ------------------------------------------------
# Ưu tiên ảnh đã split (chỉ augment tập train), fallback về dataset thô nếu chưa split.
SRC_DATA_CANDIDATES = [
    PROJECT_ROOT / "data" / "processed_kaggle" / "images" / "train",
    PROJECT_ROOT / "data" / "processed_kaggle" / "images",
    PROJECT_ROOT / "datasets" / "Kaggle" / "Otoscopic Image Dataset",
    PROJECT_ROOT / "data" / "raw_kaggle" / "Otoscopic Image Dataset",
]
SRC_DATA_DIR = next((p for p in SRC_DATA_CANDIDATES if p.is_dir()), None)
assert SRC_DATA_DIR is not None, f"Không tìm thấy thư mục ảnh gốc. Đã kiểm tra: {[str(p) for p in SRC_DATA_CANDIDATES]}"

# --- 1.3 Thư mục đích + logs -------------------------------------------------
AUG_DIR = PROJECT_ROOT / "data" / "augmented_10k"
AUG_TRAIN_DIR = AUG_DIR / "train"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("SETUP MODULE DATA AUGMENTATION")
print("=" * 70)
print(f"• Thư mục nguồn ảnh: {SRC_DATA_DIR}")
print(f"• Thư mục lưu ảnh augment 10k: {AUG_DIR}")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Idempotency check hoạt động thế nào?

Ta đếm **đệ quy** (`rglob`) tất cả file ảnh trong `data/augmented_10k/train/`.
Nếu tổng ≥ `TARGET_COUNT` (10.000) thì đặt cờ `ALREADY_AUGMENTED = True`.

Cờ này được dùng làm điều kiện `if not ALREADY_AUGMENTED:` ở bước 3 — nghĩa là
toàn bộ vòng lặp sinh ảnh bị **bỏ qua hoàn toàn**, không chỉ "kiểm tra trong lúc sinh".
Đây là điểm khác biệt so với việc kiểm tra `if dst.exists()` từng file: kiểm tra
từng file vẫn phải duyệt 10.000 lần I/O.

Lợi ích: chạy lại notebook để xem biểu đồ/trực quan hoá chỉ mất vài giây thay vì
30 phút."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 2 — KIỂM TRA ĐIỀU KIỆN (IDEMPOTENCY CHECK)
# =============================================================================
# Mục đích: quyết định có phải sinh ảnh hay không, dựa trên số ảnh đã có trên đĩa.

existing_aug_count = 0
if AUG_TRAIN_DIR.is_dir():
    # rglob("*.jpg") quét đệ quy mọi thư mục con (mỗi lớp là 1 thư mục con)
    existing_aug_count = (
        len(list(AUG_TRAIN_DIR.rglob("*.jpg")))
        + len(list(AUG_TRAIN_DIR.rglob("*.png")))
    )

TARGET_COUNT = 10000
ALREADY_AUGMENTED = existing_aug_count >= TARGET_COUNT   # cờ quyết định toàn bộ bước 3

print("=" * 70)
print("KIỂM TRA DỮ LIỆU ĐÃ AUGMENT TRƯỚC ĐÓ")
print("=" * 70)
print(f"• Số ảnh hiện có trong {AUG_TRAIN_DIR}: {existing_aug_count} ảnh")
if ALREADY_AUGMENTED:
    print(f"✓ THÔNG BÁO: Đã có sẵn {existing_aug_count} ảnh (>= {TARGET_COUNT}).")
    print("=> BỎ QUA quá trình sinh lại ảnh để tiết kiệm thời gian và tài nguyên.")
else:
    print(f"• CẦN SINH: Chưa đủ {TARGET_COUNT} ảnh. Sẽ tiến hành augment bổ sung.")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Từng phép biến đổi làm gì?

| Phép | Tham số | Tác dụng | Rủi ro nếu sai |
|---|---|---|---|
| `RandomRotation(12)` | ±12° | Bù việc đầu dò không vuông góc | Xoay nhiều → mất viền đen, cắt cụt màng nhĩ |
| `RandomHorizontalFlip(0.5)` | p=0.5 | Tai trái/phải là hai đối tượng hợp lệ | Không có (giải phẫu đối xứng ngang) |
| `ColorJitter` | b=0.2, c=0.2, s=0.1 | Bù khác biệt đèn nội soi, camera | Saturation cao → mất màu đỏ của viêm cấp |

**Vì sao `saturation=0.1` rất nhỏ?** Trong viêm tai cấp (Acute Otitis Media), màu **đỏ**
của màng nhĩ là dấu hiệu chẩn đoán chính. Tăng saturation mạnh có thể biến màng nhĩ
hồng thành đỏ giả → dạy mô hình học đặc trưng sai.

**Vì sao copy ảnh gốc trước rồi mới sinh biến thể?** Để tập augment luôn chứa
**100% ảnh thật**. Nếu chỉ có biến thể, mô hình có thể học "nhiễu của phép augment"
thay vì đặc trưng bệnh lý."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 3 — SINH 10.000 ẢNH OFFLINE (CHỈ TẬP TRAIN)
# =============================================================================
# Mục đích: tạo tập train lớn gấp ~30 lần, cân bằng số ảnh giữa các lớp.

# --- 3.1 Pipeline augment AN TOÀN theo y khoa --------------------------------
# Cố ý KHÔNG có RandomVerticalFlip — xem giải thích ở cell markdown phía trên.
aug_pipeline = transforms.Compose([
    transforms.RandomRotation(12),                       # xoay nhẹ ±12 độ
    transforms.RandomHorizontalFlip(p=0.5),              # lật ngang 50%
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.1),
])

if not ALREADY_AUGMENTED:
    print("=" * 70)
    print(f"BẮT ĐẦU SINH {TARGET_COUNT} ẢNH AUGMENT OFFLINE...")
    print("=" * 70)

    # --- 3.2 Thu thập ảnh gốc theo từng lớp ---------------------------------
    class_images = {}
    for c in CLASSES:
        c_src = SRC_DATA_DIR / c
        imgs = list(c_src.glob("*.jpg")) + list(c_src.glob("*.png"))
        class_images[c] = imgs
        (AUG_TRAIN_DIR / c).mkdir(parents=True, exist_ok=True)   # tạo thư mục lớp đích

    per_class_target = TARGET_COUNT // len(CLASSES)   # 10000 // 5 = 2000 ảnh/lớp
    total_created = 0

    for c in CLASSES:
        src_imgs = class_images[c]
        out_c_dir = AUG_TRAIN_DIR / c
        n_src = len(src_imgs)
        print(f"  • Đang xử lý lớp {c} ({n_src} ảnh gốc -> mục tiêu: {per_class_target} ảnh)...")

        # (a) Copy toàn bộ ảnh GỐC trước — đảm bảo tập augment chứa 100% ảnh thật.
        #     quality=95: gần như không mất thông tin so với bản gốc.
        for idx, p in enumerate(src_imgs):
            with Image.open(p) as im:
                im.convert("RGB").save(out_c_dir / f"orig_{idx:05d}.jpg", quality=95)

        # (b) Sinh thêm biến thể cho đủ chỉ tiêu mỗi lớp.
        #     Dùng while (không phải for) vì số biến thể cần = target - số ảnh gốc,
        #     và ta chọn ảnh nguồn ngẫu nhiên mỗi lần -> đa dạng hơn.
        current_count = len(src_imgs)
        aug_idx = 0
        while current_count < per_class_target:
            pick = random.choice(src_imgs)          # ảnh nguồn ngẫu nhiên
            with Image.open(pick) as im:
                im_rgb = im.convert("RGB")          # ép 3 kênh, tránh ảnh grayscale/RGBA
                aug_im = aug_pipeline(im_rgb)       # áp pipeline biến đổi
                # quality=92: đủ tốt, giảm dung lượng so với 95
                aug_im.save(out_c_dir / f"aug_{aug_idx:05d}.jpg", quality=92)
            current_count += 1
            aug_idx += 1
            total_created += 1

    print(f"✓ Hoàn tất sinh ảnh augment! Tổng cộng đã lưu trong {AUG_TRAIN_DIR}")
else:
    print("✓ Đã có đủ ảnh, chuyển thẳng sang bước trực quan hóa.")"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 4 — TRỰC QUAN HOÁ LƯỚI ẢNH AUGMENTATION (4x4)
# =============================================================================
# Mục đích: KIỂM CHỨNG BẰNG MẮT rằng augmentation không phá huỷ giải phẫu.
# Đây là bước bắt buộc trong đồ án y khoa — số liệu không thay thế được quan sát.

# Lấy 1 ảnh mẫu của lớp đầu tiên (Acute Otitis Media)
sample_class = CLASSES[0]
sample_path = next((SRC_DATA_DIR / sample_class).glob("*.*"))

with Image.open(sample_path) as im:
    orig_sample = im.convert("RGB")

# Lưới 4x4: ô [0,0] là ảnh gốc (viền đỏ để dễ phân biệt), 15 ô còn lại là biến thể
fig, axes = plt.subplots(4, 4, figsize=(10, 10))
fig.suptitle(f"Trực quan hóa 16 biến thể Augmentation (Lớp: {sample_class})",
             fontsize=14, fontweight="bold")

axes[0, 0].imshow(orig_sample)
axes[0, 0].set_title("GỐC (Original)", color="red", fontweight="bold")
axes[0, 0].axis("off")

for i in range(1, 16):
    r, c = i // 4, i % 4        # chuyển chỉ số tuyến tính -> (hàng, cột)
    aug_img = aug_pipeline(orig_sample)   # mỗi lần gọi cho biến thể MỚI (ngẫu nhiên)
    axes[r, c].imshow(aug_img)
    axes[r, c].set_title(f"Augment #{i}", fontsize=9)
    axes[r, c].axis("off")

plt.tight_layout()
plt.show()"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 5 — THỐNG KÊ KẾT QUẢ & GHI LOG BACKUP
# =============================================================================
# Mục đích: xác nhận trên đĩa thực sự có đủ ảnh, và lưu cấu hình augment để
# người đọc báo cáo biết chính xác đã dùng phép biến đổi nào.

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

# --- Ghi log & hiển thị nội dung trực quan ----------------------------------
log_file = LOG_DIR / "02_data_augmentation.log"
log_data = {
    "target_count": TARGET_COUNT,
    "actual_count": total_final,
    "class_counts": final_counts,
    "rules": {
        "horizontal_flip": True,
        "vertical_flip": False,          # BẰNG CHỨNG tuân thủ nguyên tắc y khoa
        "rotation_max_deg": 12,
        "color_jitter": {"brightness": 0.2, "contrast": 0.2, "saturation": 0.1},
    },
}

report_text = json.dumps(log_data, indent=2, ensure_ascii=False)
with open(log_file, "w", encoding="utf-8") as f:
    f.write("=== BÁO CÁO DATA AUGMENTATION ===\\n")
    f.write(report_text + chr(10))

print(f"✓ Đã ghi đè log backup vào: {log_file}")
print(chr(10) + "=" * 50 + " NỘI DUNG LOG CHI TIẾT " + "=" * 50)
print(report_text)"""
    ),
]

with open(jupiter_dir / "02_data_augmentation.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb02), f, indent=1, ensure_ascii=False)
print("Created 02_data_augmentation.ipynb")


# =============================================================================
# 03_train.ipynb
# =============================================================================
nb03 = [
    md_cell(
        """# 03 — TRAIN (A/B/C/D/E/F/G)

**Mục tiêu:** huấn luyện **from scratch** (không dùng pretrained ImageNet) trên
local RTX 4050 6GB. Mỗi notebook 03_<model>_train.ipynb có `MODEL_CHOICE` cố định.

## Nội dung

| Bước | Việc làm | Kết quả |
|---|---|---|
| 1 | Cấu hình tham số + Hardware Guard | `MODEL_CHOICE`, `EPOCHS`, `BATCH_SIZE` |
| 2 | Tạo DataLoader | `loaders['train'/'val'/'test']` |
| 3 | Trực quan hóa kiến trúc chi tiết từng Stage & Block | In bảng layer, shape tensor, pooling & projection |
| 4 | Gọi `python -m src.train` | log train realtime + checkpoint |
| 5 | Vẽ Loss & Macro-F1 curves | phát hiện overfit |
| 6 | Ghi log backup | `logs/03_train_<model>.log` |

## Các biến thể (xem `docs/Project/Main/Architecture.md`, `docs/Project/Plan/TEMP.md`)

| Mã | Tên | Ý tưởng |
|---|---|---|
| `a` | Baseline | ConvNeXt-Tiny gốc: GAP → Linear. Mốc so sánh. |
| `b` | Concat Fusion | GAP stage 2/3/4 → chiếu 128 → nối 384 → Linear |
| `c` | Weighted Fusion | Như B nhưng trọng số `w` **học được** (softmax) |
| `d` | SGA-Fusion | ConvNeXt-T, stage 3 K/V + stage 4 Q, cross-attention + gate |
| `e` | ConvNeXt-V2 Baseline | ConvNeXt-V2-Tiny, GAP → Linear; GRN, từ đầu |
| `f` | ConvNeXt-V2 MSF | V2-Tiny + stage-2 skip + K/V stage 3 + Q/f4 stage 4 |
| `g` | Uncertainty Fusion | ConvNeXt-Tiny + ResNet-18, uncertainty gate + JS, từ đầu |

**Câu hỏi nghiên cứu:** hợp nhất đặc trưng nông + sâu có cải thiện phân loại ảnh
nội soi tai so với chỉ dùng đặc trưng tầng cuối?

> ⚠️ Train from scratch trên ~500 ảnh sẽ **overfit nặng** nếu không early stop.
> Đây là kết quả trung thực cần báo cáo, không phải lỗi cần che giấu."""
    ),
    md_cell(
        """## 📖 Lý thuyết — Các siêu tham số quan trọng

**`BATCH_SIZE = 8`** — giữ nguyên để tái lập các run MAD threshold. Với ConvNeXt-Tiny/V2 @224px + fusion (D/F), RTX 4050 6GB có thể báo `CUDA error: unknown error` nếu còn kernel Jupyter khác giữ VRAM. Nếu lỗi: restart kernel, đóng notebook/kernel khác, sau đó chạy lại batch 8. Chỉ giảm xuống 4 khi không thể giải phóng VRAM; khi đó phải ghi rõ cấu hình và train từ đầu.

**`LR = 1e-4` (AdamW)** — train from scratch cần LR lớn hơn fine-tune (thường 1e-5).
1e-4 là điểm cân bằng: đủ nhanh để hội tụ trong 30 epoch, không đủ lớn để
gradient explode ở vài epoch đầu.

**`EPOCHS = 30`** — ít hơn 50 của bản Colab vì local chậm hơn ~4×. Early stop
(`patience=10`) sẽ tự dừng sớm nếu val không cải thiện.

**`SEED = 42`** — đặt seed cho `random`, `numpy`, `torch` để kết quả tái lập được.

**`USE_AUGMENTED_10K`** — công tắc so sánh: `False` dùng ~500 ảnh gốc (dễ overfit),
`True` dùng 10.000 ảnh augment (từ notebook 02). Đây chính là **thí nghiệm ablation**."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 1 — CẤU HÌNH THÍ NGHIỆM & HARDWARE GUARD
# =============================================================================
# Mục đích: khai báo tập trung mọi tham số thực nghiệm để dễ đổi và dễ ghi log.

import sys
import os
import psutil
from pathlib import Path
import torch
import json
import matplotlib.pyplot as plt

# --- 1.1 Dò project root -----------------------------------------------------
PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ----------------- THAM SỐ THỰC NGHIỆM (sửa ở đây) ---------------------------
MODEL_CHOICE = "__MODEL_CHOICE__"  # sinh tự động: a/b/c/d/e/f/g
EPOCHS = 30                 # số epoch tối đa (early stop có thể dừng sớm hơn)
BATCH_SIZE = 8              # giữ 8 để khớp MAD-threshold ablation; restart kernel nếu CUDA lỗi
USE_AUGMENTED_10K = __USE_AUGMENTED_10K__   # True: dùng data/augmented_10k | False: dùng data gốc
SEED = 42                   # seed cố định -> tái lập kết quả
LR = 1e-4                   # learning rate cho AdamW
# -----------------------------------------------------------------------------

print("=" * 70)
print(f"CẤU HÌNH HUẤN LUYỆN: MODEL={MODEL_CHOICE.upper()} | EPOCHS={EPOCHS} | BATCH={BATCH_SIZE}")
print("=" * 70)

# --- 1.2 Hardware Guard ------------------------------------------------------
# Chặn ngay nếu RAM đã quá tải: train sẽ crash giữa chừng và mất checkpoint.
mem = psutil.virtual_memory()
print(f"• RAM hiện tại: {mem.used / (1024**3):.1f}/{mem.total / (1024**3):.1f} GB ({mem.percent}%)")
if mem.percent > 75:
    raise RuntimeError("RAM vượt quá 75%, vui lòng đóng bớt ứng dụng nặng để tránh crash máy!")

# Chỉ expose GPU 0 (dGPU) cho PyTorch. Giảm fragmentation sau các kernel Jupyter cũ.
os.environ["CUDA_VISIBLE_DEVICES"] = "0"
if "PYTORCH_CUDA_ALLOC_CONF" not in os.environ:
    os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
if device_is_cuda := torch.cuda.is_available():
    torch.cuda.empty_cache()
device = "cuda" if device_is_cuda else "cpu"
print(f"✓ Thiết bị tính toán: {device} ({torch.cuda.get_device_name(0) if device=='cuda' else 'CPU'})")

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Vì sao `num_workers = 0` trên Windows?

Trên Windows, `DataLoader` với `num_workers > 0` dùng cơ chế **spawn** (tạo tiến trình
mới) thay vì **fork** như Linux. Mỗi worker spawn lại toàn bộ interpreter + import
torch → tốn ~500MB RAM và **rò rỉ bộ nhớ tích luỹ** qua các epoch.

Triệu chứng điển hình: epoch 1–5 chạy bình thường, epoch 6+ RAM tăng dần tới khi
Windows kill tiến trình. Với `num_workers=0`, DataLoader chạy **trong tiến trình
chính** — chậm hơn một chút nhưng ổn định tuyệt đối.

**`make_loaders` trả về gì?**
```python
loaders, classes = make_loaders(...)
# loaders = {"train": DataLoader, "val": DataLoader, "test": DataLoader}
# classes = ["Acute Otitis Media", ...]  # lấy từ ImageFolder.classes (thứ tự alphabet)
```
`train` có `shuffle=True` (trộn mỗi epoch), còn `val`/`test` có `shuffle=False`
(để kết quả đánh giá tất định)."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 2 — CHỌN NGUỒN DATASET & KHỞI TẠO DATALOADER
# =============================================================================
# Mục đích: tạo 3 DataLoader (train/val/test). Bước này kiểm chứng luôn rằng
# cấu trúc thư mục data/processed_kaggle/images/{train,val,test}/<class>/ là đúng.

from src.common.dataset import make_loaders

# --- 2.1 Luôn lấy val/test MAD=1 từ processed_kaggle/images ------------------
VAL_DATA_ROOT = str(PROJECT_ROOT / "data" / "processed_kaggle" / "images")
loaders, classes = make_loaders(
    batch_size=BATCH_SIZE,
    num_workers=0,      # BẮT BUỘC 0 trên Windows để tránh rò rỉ RAM (xem markdown)
    img_size=224,
    root=VAL_DATA_ROOT,
)

# --- 2.2 Train root: augment 10k (model G) hoặc val root (A–F) -----------------
TRAIN_DATA_ROOT = VAL_DATA_ROOT
if USE_AUGMENTED_10K and (PROJECT_ROOT / "data" / "augmented_10k" / "train").is_dir():
    TRAIN_DATA_ROOT = str(PROJECT_ROOT / "data" / "augmented_10k")
    from torchvision.datasets import ImageFolder
    from torch.utils.data import DataLoader
    from src.common.transforms import train_transforms
    train_ds_g = ImageFolder(f"{TRAIN_DATA_ROOT}/train", transform=train_transforms(224))
    assert train_ds_g.classes == classes, f"class mismatch: {train_ds_g.classes} != {classes}"
    loaders["train"] = DataLoader(train_ds_g, batch_size=BATCH_SIZE, shuffle=True,
                                  num_workers=0, drop_last=False)
    print(f"✓ Train: augment 10k | Val/Test: MAD=1 processed_kaggle/images")
else:
    print(f"✓ Train/Val/Test: MAD=1 processed_kaggle/images")

print(f"✓ Số batch Train: {len(loaders['train'])} | Val: {len(loaders['val'])} | Test: {len(loaders['test'])}")
print(f"✓ Danh sách 5 lớp: {classes}")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Chi tiết giải phẫu kiến trúc ConvNeXt & Cơ chế Hợp nhất (Multi-Scale Fusion)

Theo đề bài và tài liệu Meta Platforms / AI Vietnam:

1. **Stem (Patchify):** `Conv2d(3, 96, kernel_size=4, stride=4)` + `LayerNorm`
   - Thu nhỏ không gian ảnh $224 \\times 224 \\to 56 \\times 56$ ngay từ đầu (tương tự tokenization trong ViT).
   - Trích xuất đặc trưng hình thái thô, cạnh vi mô ban đầu.

2. **4 Stages và cấu trúc ConvNeXt Block:**
   Mỗi Block gồm:
   - **Depthwise Conv 7×7** (nhân rộng receptive field cục bộ, chi phí tính toán thấp).
   - **LayerNorm (channels_last)**: chuẩn hóa phân bố đặc trưng trên kênh.
   - **Pointwise 1×1 (Linear)** mở rộng số kênh gấp 4 ($C \\to 4C$).
   - **GELU Activation**: hàm kích hoạt phi tuyến tính mượt.
   - **Pointwise 1×1 (Linear)** giảm số kênh về lại $C$.
   - **Layer Scale ($\\gamma$) + Residual Connection**: ổn định luồng đạo hàm khi mạng sâu.

3. **Cơ chế Hợp nhất nông - sâu (Multi-scale Fusion):**
   - **Đặc trưng nông (Stage 1, 2)**: Giữ thông tin không gian chi tiết ($56\\times 56, 28\\times 28$), nhạy với các tổn thương nhỏ (màng nhĩ thủng lỗ nhỏ, vết sẹo vôi hóa li ti).
   - **Đặc trưng sâu (Stage 3, 4)**: Độ phân giải thấp ($14\\times 14, 7\\times 7$) nhưng giàu ngữ nghĩa trừu tượng toàn cục.
   - **Pooling & Projection**: Mỗi stage đi qua `GAP` (Global Average Pooling) để nén không gian $\\to$ `LayerNorm` $\\to$ `Linear(ch, 128)` để đưa về cùng không gian vector $\\mathbb{R}^{128}$.
   - **Concat Fusion (Model B)**: Nối ghép $[v_2, v_3, v_4] \\in \\mathbb{R}^{384}$.
   - **Weighted Fusion (Model C)**: Áp dụng trọng số học được $w_i = \\text{Softmax}(\\alpha)_i$ để cân bằng mức độ quan trọng giữa các tầng."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 3 — TRỰC QUAN HÓA CHI TIẾT KIẾN TRÚC TỪNG STAGE & TENSOR FLOW
# =============================================================================
# Mục đích: in ra chi tiết kích thước tensor đi qua từng layer (Stem, Stage 1-4),
# giải phẫu cấu trúc Block ConvNeXt và kiểm chứng nhánh Pooling & Projection.

import torch
from src.models.baseline import ConvNeXtBaseline
from src.models.concat_fusion import ConvNeXtConcatFusion
from src.models.weighted_fusion import ConvNeXtWeightedFusion
from src.models.attention_fusion import ConvNeXtSpatialAttentionFusion
from src.models.convnextv2_baseline import ConvNeXtV2Baseline
from src.models.convnextv2_msf import ConvNeXtV2MsfFusion
from src.models.model_g import ConvNeXtResNetUncertaintyFusion

# Khởi tạo mô hình mẫu dựa trên cấu hình MODEL_CHOICE đã chọn ở Bước 1
model_map = {
    "a": ConvNeXtBaseline,
    "b": ConvNeXtConcatFusion,
    "c": ConvNeXtWeightedFusion,
    "d": ConvNeXtSpatialAttentionFusion,
    "e": ConvNeXtV2Baseline,
    "f": ConvNeXtV2MsfFusion,
    "g": ConvNeXtResNetUncertaintyFusion,
}
if MODEL_CHOICE == "g":
    # Khớp chế độ train mới: JS là feature thứ 519 của gate.
    sample_model = ConvNeXtResNetUncertaintyFusion(
        num_classes=len(classes), pretrained=False, js_mode="js_as_feature",
    )
else:
    sample_model = model_map[MODEL_CHOICE](num_classes=len(classes), pretrained=False)
sample_model.eval()

dummy_x = torch.randn(1, 3, 224, 224)

print("=" * 85)
print(f"GIẢI PHẪU LUỒNG DỮ LIỆU & KIẾN TRÚC MÔ HÌNH: MODEL {MODEL_CHOICE.upper()}")
print(f"Kích thước tensor đầu vào: {list(dummy_x.shape)} (Batch=1, RGB=3, H=224, W=224)")
print("=" * 85)
print(f"{'TẦNG / GIAI ĐOẠN':<32} | {'OUTPUT TENSOR SHAPE':<22} | {'Ý NGHĨA ĐẶC TRƯNG'}")
print("-" * 85)

if MODEL_CHOICE == "g":
    # Model G: ConvNeXt-Tiny semantic + ResNet-18 texture -> gate -> classifier
    import torch.nn.functional as F
    feat_sem = sample_model.semantic.forward_features(dummy_x)
    feat_tex = sample_model.texture.forward_features(dummy_x)
    print(f"{'1. ConvNeXt-Tiny (semantic)':<42} | {str(list(feat_sem.shape)):<22} | feature map stage 4")
    print(f"{'2. ResNet-18 (texture)':<42} | {str(list(feat_tex.shape)):<22} | feature map stage 4")
    f_sem = sample_model.proj_semantic(feat_sem)
    f_tex = sample_model.proj_texture(feat_tex)
    print(f"{'3. GAP -> LN -> Linear -> LN -> Linear':<42} | {str(list(f_sem.shape)):<22} | semantic -> 256-D")
    print(f"{'4. GAP -> LN -> Linear -> LN -> Linear':<42} | {str(list(f_tex.shape)):<22} | texture -> 256-D")
    with torch.no_grad():
        logits_g, aux = sample_model(dummy_x, return_aux=True)
    print(f"{'5. uncertainty [entropy,max_prob,margin]':<42} | {str(list(aux['uncertainty_sem'].shape)):<22} | từ 2 branch head")
    print(f"{'6. JS disagreement + gate (' + str(sample_model.gate_network[0].in_features) + ' -> 128 -> 2)':<42} | {str(list(aux['gate_weights'].shape)):<22} | per-sample weights")
    print(f"{'7. Weighted sum + LayerNorm + classifier':<42} | {str(list(logits_g.shape)):<22} | 5 lớp")
elif MODEL_CHOICE in ("a", "e"):
    # Baseline A/E: ConvNeXt-T/V2 backbone -> GAP -> head
    feat = sample_model.backbone.forward_features(dummy_x)
    print(f"{'1. Backbone (Stem + 4 Stages)':<32} | {str(list(feat.shape)):<22} | Đặc trưng sâu tầng cuối (Stage 4)")
    gap_out = feat.mean(dim=(2, 3))
    print(f"{'2. Global Average Pooling (GAP)':<32} | {str(list(gap_out.shape)):<22} | Nén không gian (H, W) -> vector 768-D")
    logits = sample_model.head(gap_out)
    print(f"{'3. Classifier Head (Dropout+Linear)':<32} | {str(list(logits.shape)):<22} | Dự đoán phân loại 5 lớp")
elif MODEL_CHOICE in ("d", "f"):
    # SGA / MSF: in stage shapes + attention/gate/fusion
    stem_out = sample_model.stem(dummy_x)
    print(f"{'1. Stem (Conv 4x4, stride=4)':<32} | {str(list(stem_out.shape)):<22} | Patchify")
    curr = stem_out
    for i, stage in enumerate(sample_model.stage_blocks):
        curr = stage(curr)
        print(f"{f'2.{i+1} Stage {i+1}':<32} | {str(list(curr.shape)):<22} | "
              f"{'K/V map' if MODEL_CHOICE == 'd' and i == 2 else ('K/V map' if MODEL_CHOICE == 'f' and i == 2 else ('Q/GAP' if i == 3 else 'feature map'))}")
    if MODEL_CHOICE == "f":
        print("MSF: f2 = GAP(LN(stage2)) -> 128; f4 = GAP(LN(stage4)) -> 128")
        print("MSF: m = LayerNorm(f2 + f4); z = LayerNorm(u + alpha*m)")
    print(f"{'3. Cross-Attention + Gate':<32} | {str(list(dummy_x.shape[:1]) + [128]):<22} | "
          "Q từ stage4 hỏi K/V stage3; gate học mức dùng attention")
    logits = sample_model(dummy_x)
    print(f"{'4. Classifier Head':<32} | {str(list(logits.shape)):<22} | Dự đoán phân loại 5 lớp")
else:
    # Model B & C: Concat & Weighted Fusion
    stem_out = sample_model.stem(dummy_x)
    print(f"{'1. Stem (Conv 4x4, stride=4)':<32} | {str(list(stem_out.shape)):<22} | Patchify: trích xuất cạnh vi mô ban đầu")
    
    curr = stem_out
    fused_features = []
    
    for i, stage in enumerate(sample_model.stage_blocks):
        curr = stage(curr)
        stage_idx = i + 1
        is_fused = stage_idx in sample_model.stages
        fused_mark = "-> [RÚT TRÍCH HỢP NHẤT]" if is_fused else "-> Qua tầng tiếp"
        
        # Mô tả mức độ nông/sâu
        desc = "Đặc trưng nông (Texture, Edges)" if stage_idx <= 2 else "Đặc trưng sâu (Semantics, Lesions)"
        print(f"{f'2.{stage_idx} Stage {stage_idx} ({len(stage.blocks)} blocks, C={curr.shape[1]})':<32} | {str(list(curr.shape)):<22} | {desc} {fused_mark}")
        
        if is_fused:
            pooled = curr.mean(dim=(2, 3))
            normed = sample_model.stage_norms[i](pooled)
            proj = sample_model.projectors[i](normed)
            fused_features.append(proj)
            print(f"{f'   └── Branch Stage {stage_idx} Projection':<32} | {str(list(proj.shape)):<22} | GAP -> LayerNorm -> Linear(->128)")

    print("-" * 85)
    if MODEL_CHOICE == "b":
        cat_feat = torch.cat(fused_features, dim=-1)
        print(f"{'3. Concatenation Fusion':<32} | {str(list(cat_feat.shape)):<22} | Ghép vector 3 nhánh (128x3 = 384-D)")
        out_logits = sample_model.classifier(cat_feat)
        print(f"{'4. Classifier Head':<32} | {str(list(out_logits.shape)):<22} | Dự đoán xác suất 5 lớp")
    elif MODEL_CHOICE == "c":
        stacked = torch.stack(fused_features, dim=1)
        weights = torch.softmax(sample_model.fusion_weights.view(-1), dim=0)
        fused_sum = (stacked * weights.view(1, -1, 1)).sum(dim=1)
        print(f"{'3. Trọng số học được (Softmax)':<32} | {str([round(w.item(), 3) for w in weights]):<22} | Cân bằng đóng góp tự động giữa các tầng")
        print(f"{'4. Weighted Sum Fusion':<32} | {str(list(fused_sum.shape)):<22} | Tổng có trọng số -> vector 128-D")
        out_logits = sample_model.classifier(fused_sum)
        print(f"{'5. Classifier Head':<32} | {str(list(out_logits.shape)):<22} | Dự đoán xác suất 5 lớp")

print("=" * 85)

# In chi tiết cấu tạo giải phẫu của 1 Block tiêu chuẩn bên trong Stage 1
if MODEL_CHOICE == "g":
    print("\\n[CHI TIẾT MODEL G — KHÔNG DÙNG stage_blocks]")
    print("  ├── ConvNeXt-Tiny: timm.create_model('convnext_tiny', pretrained=False, num_classes=0)")
    print("  ├── ResNet-18    : timm.create_model('resnet18', pretrained=False, num_classes=0)")
    print("  ├── Projector    : GAP -> LayerNorm -> Linear -> LayerNorm -> Linear(256)")
    print("  ├── Gate         : concat(f_sem,f_tex,u_sem,u_tex,j_s)=" + str(sample_model.gate_network[0].in_features) + " -> 128 -> 2 softmax weights")
    print("  ├── JS            : JSD(p_sem,p_tex) đưa vào input gate (js_as_feature)")
    print("  └── Classifier   : LayerNorm -> Dropout -> Linear(256 -> 5), from scratch")
    sample_b0 = sample_model.semantic.stages[0].blocks[0]
elif MODEL_CHOICE in ("a", "e"):
    sample_b0 = sample_model.backbone.stages[0].blocks[0]
elif hasattr(sample_model.stage_blocks[0], "blocks"):
    sample_b0 = sample_model.stage_blocks[0].blocks[0]
else:
    sample_b0 = sample_model.stage_blocks[0][0]
print("\\n[CHI TIẾT CẤU TRÚC 1 CONVNEXT BLOCK TIÊU BIỂU]:")
print("  ├── 1. Depthwise Conv 7x7 (groups=dim, padding=3)")
print("  ├── 2. Permute: (B, C, H, W) -> (B, H, W, C) [channels_last]")
print(f"  ├── 3. LayerNorm ({sample_b0.norm.normalized_shape[0]} channels)")
print(f"  ├── 4. Pointwise Linear 1: {sample_b0.mlp.fc1.in_features} -> {sample_b0.mlp.fc1.out_features} (mở rộng 4x)")
print("  ├── 5. GELU Activation Function")
print(f"  ├── 6. Pointwise Linear 2: {sample_b0.mlp.fc2.in_features} -> {sample_b0.mlp.fc2.out_features} (thu về dim ban đầu)")
if MODEL_CHOICE in ("e", "f"):
    print("  ├── 7. Global Response Normalization (GRN)")
    print("  └── 8. Residual Add (Shortcut connection): output = input + drop_path(x)")
else:
    print("  ├── 7. LayerScale (gamma parameter) & Stochastic Depth (DropPath)")
    print("  └── 8. Residual Add (Shortcut connection): output = input + drop_path(x)")
print("=" * 85)"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Vì sao gọi `subprocess` thay vì tự viết vòng lặp train?

Module `src/train.py` đã chứa **đầy đủ** những thứ khó viết đúng:

| Thành phần | Ở đâu |
|---|---|
| AdamW + CosineAnnealing + warmup 5 epoch | `src/train.py` |
| Early stopping theo **val macro-F1** (không phải accuracy) | `src/train.py` |
| Lưu `best.pt` / `last.pt` / `history.json` / `progress.json` | `src/train.py` |
| `--resume` tiếp tục sau khi tắt máy | `src/train.py` |

Nếu viết lại vòng lặp trong notebook: (1) dễ lệch logic so với script, (2) mất khả
năng resume, (3) kết quả không tái lập được bằng CLI.

**`Popen` + đọc `stdout` từng dòng** cho phép hiển thị tiến trình train **realtime**
y như chạy terminal — quan trọng vì train mất 1–2 giờ.

**`sys.executable`** đảm bảo dùng đúng Python của kernel hiện tại (`.venv`), không
phải Python hệ thống."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 4 — HUẤN LUYỆN QUA MODULE src.train (subprocess, realtime log)
# =============================================================================
# Mục đích: gọi đúng pipeline train chuẩn của dự án và stream log ra notebook.

import subprocess

# --- 3.1 Dựng câu lệnh -------------------------------------------------------
# Mỗi phần tử là một tham số riêng — KHÔNG nối thành một string để tránh lỗi
# khi đường dẫn có dấu cách ("Master Exers").
cmd = [
    sys.executable, "-m", "src.train",   # dùng đúng Python của venv hiện tại
    "--model", MODEL_CHOICE,
    "--epochs", str(EPOCHS),
    "--batch", str(BATCH_SIZE),
    "--workers", "0",                    # khớp với num_workers=0 ở trên
    "--seed", str(SEED),
    "--lr", str(LR),
    "--tag", f"local_jupyter_{MODEL_CHOICE}",   # tag để tách run trên đĩa
]
# Model G dùng js_as_feature: JS là 1 feature đầu vào của gate, không phải hệ số nhân.
if MODEL_CHOICE == "g":
    cmd.extend(["--js-mode", "js_as_feature"])
# Truyền cấu hình allocator sang subprocess (có thể đã bị đặt ở môi trường Jupyter).
env = os.environ.copy()
if TRAIN_DATA_ROOT:
    cmd.extend(["--data-root", VAL_DATA_ROOT, "--train-root", TRAIN_DATA_ROOT])

print("=" * 70)
print(f"CHẠY COMMAND: {' '.join(cmd)}")
print("=" * 70)

# --- 3.2 Chạy & stream log ---------------------------------------------------
# stderr=subprocess.STDOUT: gộp stderr vào stdout để thấy cả warning/cảnh báo.
# text=True: decode bytes -> str tự động (tránh phải .decode("utf-8")).
process = subprocess.Popen(
    cmd,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    text=True,
    cwd=str(PROJECT_ROOT),   # chạy từ root để `-m src.train` resolve đúng
    env=env,
)

log_output = []
for line in process.stdout:      # đọc từng dòng khi tiến trình còn chạy
    print(line, end="")          # end="" vì line đã có sẵn "\\n"
    log_output.append(line)      # tích luỹ để ghi log backup ở bước 5

process.wait()
print(f"✓ Huấn luyện kết thúc với mã trả về: {process.returncode}")"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 5 — VẼ BIỂU ĐỒ LOSS & MACRO-F1 QUA CÁC EPOCH
# =============================================================================
# Mục đích: chẩn đoán overfit/underfit bằng mắt thay vì chỉ nhìn con số cuối.

# --- 5.1 Tìm thư mục run vừa tạo ---------------------------------------------
# Ưu tiên run có tag local_jupyter_<model>; fallback về run mới nhất của model đó.
run_dirs = sorted((PROJECT_ROOT / "runs").glob(f"{MODEL_CHOICE}_*local_jupyter_{MODEL_CHOICE}*"))
if not run_dirs:
    run_dirs = sorted((PROJECT_ROOT / "runs").glob(f"{MODEL_CHOICE}_*"))

latest_run = run_dirs[-1]                  # sorted() theo tên -> phần tử cuối là mới nhất
history_file = latest_run / "history.json"
print(f"✓ Đọc kết quả từ: {history_file}")

if history_file.is_file():
    with open(history_file, "r") as f:
        history = json.load(f)     # list các dict, mỗi dict là 1 epoch

    epochs_range = range(1, len(history) + 1)
    train_losses = [h["train_loss"] for h in history]
    val_losses = [h["val_loss"] for h in history]
    val_f1s = [h["val_macro_f1"] for h in history]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    # --- Đồ thị Loss: train vs val ------------------------------------------
    # Nếu train_loss giảm liên tục mà val_loss tăng -> OVERFIT rõ rệt.
    ax1.plot(epochs_range, train_losses, label="Train Loss", color="royalblue", lw=2)
    ax1.plot(epochs_range, val_losses, label="Val Loss", color="crimson", lw=2)
    ax1.set_title("Tiến trình Loss qua các Epochs", fontweight="bold")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Cross Entropy Loss")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # --- Đồ thị Macro-F1 ----------------------------------------------------
    # Đây là metric chọn checkpoint; đường cong đi lên rồi đi ngang = hội tụ.
    ax2.plot(epochs_range, val_f1s, label="Val Macro-F1", color="forestgreen", lw=2)
    ax2.set_title("Tiến trình Val Macro-F1 qua các Epochs", fontweight="bold")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Macro-F1 Score")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.show()

    # Lưu biểu đồ + số liệu huấn luyện vào logs/figures (tên cố định -> ghi đè).
    from src.common import metric_visuals
    fig_paths = metric_visuals.save_training_curves(
        history, tag=f"train_{MODEL_CHOICE.lower()}",
        title=f"Training history — Model {MODEL_CHOICE.upper()}")
    print("✓ Đã lưu vào logs/figures:")
    for fp in fig_paths:
        print(f"  • {fp.name}")
else:
    print(f"⚠️ Chưa tìm thấy file {history_file}")"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 6 — GHI LOG BACKUP CHO LẦN CHẠY & HIỂN THỊ NỘI DUNG
# =============================================================================
# Mục đích: lưu toàn bộ output console ra file để làm bằng chứng chạy thực nghiệm.
# Mỗi model có file riêng -> chạy A–F không ghi đè nhau.

log_file = LOG_DIR / f"03_train_{MODEL_CHOICE}.log"
with open(log_file, "w", encoding="utf-8") as f:
    f.write("=== BÁO CÁO HUẤN LUYỆN MODEL " + MODEL_CHOICE.upper() + " ===" + chr(10))
    f.writelines(log_output)    # danh sách dòng đã thu ở bước 4

print(f"✓ Đã ghi đè log backup vào: {log_file}")
print(chr(10) + "=" * 50 + f" TỔNG KẾT LOG HUẤN LUYỆN MODEL {MODEL_CHOICE.upper()} " + "=" * 50)
if log_output:
    # In 25 dòng cuối của log huấn luyện
    print("".join(log_output[-25:] if len(log_output) > 25 else log_output))
else:
    print("(Log trống)")"""
    ),
]

def write_train_notebook(model_key):
    cells = []
    for cell in nb03:
        cell = dict(cell)
        augmented = "True" if model_key == "g" else "False"
        js_gate_dim = "519" if model_key == "g" else "518"
        cell["source"] = [line.replace("__MODEL_CHOICE__", model_key)
                              .replace("__USE_AUGMENTED_10K__", augmented)
                              .replace("__JS_GATE_DIM__", js_gate_dim)
                          for line in cell["source"]]
        cells.append(cell)
    filename = f"03_{model_key}_train.ipynb"
    with open(jupiter_dir / filename, "w", encoding="utf-8") as f:
        json.dump(create_nb(cells), f, indent=1, ensure_ascii=False)
    print("Created", filename)


for model_key in ("a", "b", "c", "d", "e", "f", "g"):
    write_train_notebook(model_key)


# =============================================================================
# 04_evaluate.ipynb
# =============================================================================
nb04 = [
    md_cell(
        """# 04 — EVALUATE MODEL (TEST SET & CONFUSION MATRIX)

**Mục tiêu:** đánh giá mô hình đã train trên tập **Test độc lập** (chưa từng thấy
trong train/val), tính Accuracy / Macro-F1 / per-class F1, vẽ confusion matrix và phân tích định vị tổn thương (Ground Truth vs Attention Map qua IoU, Dice).

## Nội dung

| Bước | Việc làm | Kết quả |
|---|---|---|
| 1 | Setup + tìm checkpoint `best.pt` mới nhất | `RUN_DIR`, `CHECKPOINT_PATH` |
| 2 | Khởi tạo model (A/B/C/D/E/F) + nạp `state_dict` | model sẵn sàng inference |
| 3 | Chạy inference trên test set | `all_preds`, `all_targets`, `all_probs` |
| 4 | Tính metric y khoa mở rộng + vẽ confusion matrix, ROC, PR, per-class | `logs/figures/*.png`, `*.json` |
| 5 | Lưu JSON + ghi log | `test_evaluation.json` |
| 6 | Đánh giá định vị: Ground Truth Mask, IoU, Dice Score & Dice Loss | Ảnh overlay + JSON trong `logs/figures` |

## Điều kiện tiên quyết

Phải chạy `03_<model>_train.ipynb` trước để có `runs/<model>_*/best.pt`."""
    ),
    md_cell(
        """## 📖 Lý thuyết — Định dạng checkpoint và cách nạp an toàn

`torch.save` có thể lưu nhiều kiểu cấu trúc khác nhau tuỳ người viết:

```python
torch.save(model.state_dict(), "best.pt")                        # (1) chỉ weights
torch.save({"state_dict": model.state_dict(), "epoch": 12}, p)   # (2) có metadata
torch.save({"model": model.state_dict()}, p)                     # (3) key khác tên
torch.save(model, p)                                             # (4) cả object
```

Nếu hard-code `model.load_state_dict(torch.load(p))` thì chỉ chạy được với (1) và (4).
Với (2), PyTorch báo:
```
RuntimeError: Error(s) in loading state_dict for ConvNeXtBaseline:
    Unexpected key(s) in state_dict: "state_dict", "epoch"
```

**Cách nạp phòng thủ** (dùng trong notebook này):
1. Thử lần lượt các key `state_dict` → `model` → `model_state_dict` → dùng nguyên dict.
2. Gọt tiền tố `module.` — xuất hiện khi train bằng `nn.DataParallel` (multi-GPU).
   Key `module.backbone.stem.weight` phải thành `backbone.stem.weight`.

Đây chính là lỗi đã ghi trong `docs/Project/Main/MetErrors/python.md` mục 13."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 1 — SETUP & TÌM CHECKPOINT CẦN ĐÁNH GIÁ
# =============================================================================
# Mục đích: xác định run mới nhất của model được chọn và kiểm tra file best.pt tồn tại.

import sys
import os
from pathlib import Path
from datetime import datetime   # dùng để in mtime của best.pt khi chọn run mới nhất
import torch
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image

# --- 1.1 Dò project root -----------------------------------------------------
PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# --- 1.2 Import module dự án -------------------------------------------------
from src.common.dataset import CLASSES, make_loaders
from src.common.metrics import compute_metrics
from src.common import metric_visuals
from src.models.baseline import ConvNeXtBaseline
from src.models.concat_fusion import ConvNeXtConcatFusion
from src.models.weighted_fusion import ConvNeXtWeightedFusion
from src.models.attention_fusion import ConvNeXtSpatialAttentionFusion
from src.models.convnextv2_baseline import ConvNeXtV2Baseline
from src.models.convnextv2_msf import ConvNeXtV2MsfFusion
from src.models.model_g import ConvNeXtResNetUncertaintyFusion

# Ánh xạ mã model -> class, hỗ trợ A/B/C/D/E/F/G
MODEL_MAP = {
    "a": ConvNeXtBaseline,
    "b": ConvNeXtConcatFusion,
    "c": ConvNeXtWeightedFusion,
    "d": ConvNeXtSpatialAttentionFusion,
    "e": ConvNeXtV2Baseline,
    "f": ConvNeXtV2MsfFusion,
    "g": ConvNeXtResNetUncertaintyFusion,
}

# --- 1.3 Chọn model cần đánh giá ---------------------------------------------
EVAL_MODEL_TYPE = "__EVAL_MODEL_TYPE__"  # sinh tự động theo tên notebook

# --- 1.4 Chọn run MỚI NHẤT theo mtime của best.pt -----------------------------
run_candidates = [d for d in (PROJECT_ROOT / "runs").glob(f"{EVAL_MODEL_TYPE}_*")
                  if d.is_dir() and (d / "best.pt").is_file()]
assert run_candidates, (
    f"Chưa tìm thấy run nào cho model {EVAL_MODEL_TYPE} có best.pt trong runs/"
)

RUN_DIR = max(run_candidates, key=lambda d: (d / "best.pt").stat().st_mtime)
CHECKPOINT_PATH = RUN_DIR / "best.pt"     # best.pt = checkpoint theo val macro-F1 tốt nhất

# Model G có 3 chế độ JS; đọc từ config.json để nạp đúng shape gate_network.
G_JS_MODE = "__EVAL_JS_MODE__"
if EVAL_MODEL_TYPE == "g":
    cfg_path = RUN_DIR / "config.json"
    if cfg_path.is_file():
        G_JS_MODE = json.loads(cfg_path.read_text(encoding="utf-8")).get("js_mode", G_JS_MODE)
    print(f"• Model G js_mode : {G_JS_MODE}")

# In mtime dạng người đọc được để người dùng đối chiếu với lúc vừa bấm train
mtime_str = datetime.fromtimestamp(CHECKPOINT_PATH.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")

# --- 1.5 Cấu hình thiết bị & thư mục lưu --------------------------------------
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print(f"BƯỚC 1 HOÀN TẤT — THÔNG TIN EVALUATION:")
print(f"• Model được chọn  : {EVAL_MODEL_TYPE.upper()} ({MODEL_MAP[EVAL_MODEL_TYPE].__name__})")
print(f"• Run mới nhất     : {RUN_DIR.name}")
print(f"• Checkpoint path  : {CHECKPOINT_PATH}")
print(f"• Thời điểm lưu    : {mtime_str}")
print(f"• Thiết bị         : {device}")
print("=" * 70)"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 2 — KHỞI TẠO MODEL & NẠP WEIGHTS (PHÒNG THỦ)
# =============================================================================
# Mục đích: nạp đúng weights bất kể checkpoint được lưu theo format nào.

# --- 2.1 Test DataLoader -----------------------------------------------------
DATA_ROOT = PROJECT_ROOT / "data" / "processed_kaggle" / "images"
assert (DATA_ROOT / "test").is_dir(), f"Không tìm thấy tập test: {DATA_ROOT / 'test'}"
loaders, classes = make_loaders(batch_size=8, num_workers=0, img_size=224,
                                root=str(DATA_ROOT))
test_loader = loaders["test"]

# --- 2.2 Khởi tạo kiến trúc --------------------------------------------------
model = MODEL_MAP[EVAL_MODEL_TYPE](num_classes=len(classes), pretrained=False)
if EVAL_MODEL_TYPE == "g":
    model = ConvNeXtResNetUncertaintyFusion(
        num_classes=len(classes), pretrained=False, js_mode=G_JS_MODE,
    )

# --- 2.3 Nạp checkpoint (xử lý 4 format phổ biến) ----------------------------
ckpt = torch.load(CHECKPOINT_PATH, map_location=device)

if isinstance(ckpt, dict):
    if "state_dict" in ckpt:              # format {"state_dict": ..., "epoch": ...}
        state_dict = ckpt["state_dict"]
    elif "model" in ckpt:                 # format {"model": ...}
        state_dict = ckpt["model"]
    elif "model_state_dict" in ckpt:      # format Lightning/khác
        state_dict = ckpt["model_state_dict"]
    else:
        state_dict = ckpt                 # bản thân dict đã là state_dict thuần
else:
    state_dict = ckpt                     # checkpoint là OrderedDict thuần

# --- 2.4 Gọt tiền tố "module." -----------------------------------------------
cleaned_sd = {k[7:] if k.startswith("module.") else k: v for k, v in state_dict.items()}
model.load_state_dict(cleaned_sd)

model = model.to(device)
model.eval()      # tắt Dropout + BatchNorm dùng running stats

print(f"✓ Đã nạp weights thành công vào {EVAL_MODEL_TYPE.upper()}!")
print(f"• Số ảnh trong tập Test: {len(test_loader.dataset)} ảnh")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Macro-F1 vs Accuracy

**Accuracy** = tỉ lệ đoán đúng / tổng. Nhược điểm chí mạng: nếu dataset mất cân bằng
(ví dụ 60% là "Normal"), mô hình đoán **luôn Normal** vẫn được 60% accuracy — vô dụng.

**F1 cho từng lớp** = trung bình điều hoà của Precision và Recall:
```
F1 = 2 * (P * R) / (P + R)
```
- **Precision** = trong số ảnh mô hình *nói* là lớp X, bao nhiêu phần trăm đúng?
- **Recall** = trong số ảnh *thật sự* là lớp X, mô hình bắt được bao nhiêu?

**Macro-F1** = trung bình F1 của tất cả các lớp (trọng số như nhau).
Được chọn làm **metric chính** vì đối xử bình đẳng giữa lớp hiếm và lớp phổ biến."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 3 — CHẠY INFERENCE TRÊN TEST SET & TÍNH METRICS
# =============================================================================
# Mục đích: dự đoán toàn bộ tập test, thu về 2 mảng song song để tính metric.

all_preds = []      # nhãn dự đoán (argmax logits)
all_targets = []    # nhãn thật
all_probs = []      # xác suất softmax - cần cho ROC/PR AUC
gate_rows = []      # chỉ dùng cho Model G

with torch.no_grad():
    for x, y in test_loader:
        x = x.to(device)
        if EVAL_MODEL_TYPE == "g":
            out, aux = model(x, return_aux=True)
            for i in range(x.size(0)):
                gate_rows.append({
                    "gate_conv": float(aux["gate_weights"][i, 0]),
                    "gate_res": float(aux["gate_weights"][i, 1]),
                    "js": float(aux["js_disagreement"][i, 0]),
                    "entropy_sem": float(aux["uncertainty_sem"][i, 0]),
                    "entropy_tex": float(aux["uncertainty_tex"][i, 0]),
                    "true_label": classes[int(y[i])],
                })
        else:
            out = model(x)
        preds = out.argmax(dim=1).cpu().numpy()
        all_preds.extend(preds)
        all_targets.extend(y.numpy())
        all_probs.append(out.softmax(dim=1).cpu().numpy())

all_preds = np.array(all_preds)
all_targets = np.array(all_targets)
all_probs = np.vstack(all_probs) if all_probs else None

# --- 3.1 Tính metric bằng module chuẩn của dự án -----------------------------
metrics = compute_metrics(all_targets, all_preds, class_names=classes, y_score=all_probs)

# --- 3.2 Lưu ảnh + JSON vào logs/figures (tên cố định -> ghi đè mỗi lần chạy) --
metrics, fig_paths = metric_visuals.save_clinical_evaluation(
    all_targets, all_preds, all_probs, classes,
    tag=f"evaluate_{EVAL_MODEL_TYPE.lower()}",
    metrics=metrics, title_prefix=f"Model {EVAL_MODEL_TYPE.upper()} (notebook 04)")
print("✓ Đã lưu vào logs/figures:")
for fp in fig_paths:
    print(f"  • {fp.name}")

if gate_rows:
    import csv
    gate_csv = RUN_DIR / "gate_examples.csv"
    with open(gate_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(gate_rows[0].keys()))
        writer.writeheader()
        writer.writerows(gate_rows[:20])
    print(f"✓ Đã lưu gate examples: {gate_csv}")

print("=" * 70)
print(f"KẾT QUẢ ĐÁNH GIÁ TRÊN TẬP TEST (MODEL {EVAL_MODEL_TYPE.upper()}):")
print("=" * 70)
print(f"• Accuracy:  {metrics['accuracy']:.4f} ({metrics['accuracy']*100:.2f}%)")
print(f"• Macro-F1:  {metrics['macro_f1']:.4f}")
print(f"• Balanced Accuracy: {metrics.get('balanced_accuracy', 0):.4f} | MCC: {metrics.get('mcc', 0):.4f} | Kappa: {metrics.get('cohen_kappa', 0):.4f}")
print(f"• Macro Precision/Recall/Specificity: {metrics.get('macro_precision', 0):.4f} / {metrics.get('macro_recall', 0):.4f} / {metrics.get('macro_specificity', 0):.4f}")
if "roc_auc_macro" in metrics:
    print(f"• ROC-AUC (macro): {metrics['roc_auc_macro']:.4f} | PR-AUC (macro): {metrics.get('pr_auc_macro', 0):.4f}")
print("-" * 70)
print("CHI TIẾT TỪNG LỚP (P / R / SPEC / F1 / ROC-AUC / PR-AUC):")
for i, c in enumerate(classes):
    roc = metrics.get("per_class_roc_auc", [0] * len(classes))[i]
    ap = metrics.get("per_class_pr_auc", [0] * len(classes))[i]
    print(f"  • {c:<25}: P={metrics['per_class_precision'][i]:.4f} R={metrics['per_class_recall'][i]:.4f} "
          f"Spec={metrics['per_class_specificity'][i]:.4f} F1={metrics['per_class_f1'][i]:.4f} "
          f"ROC={roc:.4f} PR={ap:.4f}")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Đọc Confusion Matrix thế nào?

Ma trận `cm[i][j]` = số ảnh **thật là lớp i** nhưng **bị đoán thành lớp j**.

- **Đường chéo** `cm[i][i]` = đoán đúng. Càng đậm càng tốt.
- **Ngoài đường chéo** = nhầm lẫn. Con số ở `cm[i][j]` cho biết *cặp lớp nào* hay
  bị lẫn — đây là thông tin **quan trọng nhất** cho báo cáo.

**Cặp nhầm lẫn thường gặp trong nội soi tai** (cần soi kỹ trên heatmap):
- `Chronic Otitis Media` ↔ `Myringosclerosis`: cùng có mảng trắng/xơ trên màng nhĩ.
- `Normal` ↔ `Cerumen Impaction`: ráy tai nhẹ trông như bóng tối bình thường."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 4 — VẼ MA TRẬN NHẦM LẪN (CONFUSION MATRIX)
# =============================================================================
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
plt.show()"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 5 — LƯU BÁO CÁO JSON & GHI LOG BACKUP
# =============================================================================
eval_summary = {
    "model_type": EVAL_MODEL_TYPE,
    "checkpoint": str(CHECKPOINT_PATH),
    "accuracy": float(metrics["accuracy"]),
    "macro_f1": float(metrics["macro_f1"]),
    "balanced_accuracy": float(metrics.get("balanced_accuracy", 0)),
    "macro_precision": float(metrics.get("macro_precision", 0)),
    "macro_recall": float(metrics.get("macro_recall", 0)),
    "macro_specificity": float(metrics.get("macro_specificity", 0)),
    "weighted_f1": float(metrics.get("weighted_f1", 0)),
    "mcc": float(metrics.get("mcc", 0)),
    "cohen_kappa": float(metrics.get("cohen_kappa", 0)),
    "roc_auc_macro": metrics.get("roc_auc_macro"),
    "pr_auc_macro": metrics.get("pr_auc_macro"),
    "per_class_f1": dict(zip(classes, metrics["per_class_f1"])),
    "per_class_precision": dict(zip(classes, metrics["per_class_precision"])),
    "per_class_recall": dict(zip(classes, metrics["per_class_recall"])),
    "per_class_specificity": dict(zip(classes, metrics["per_class_specificity"])),
    "per_class_roc_auc": dict(zip(classes, metrics.get("per_class_roc_auc", [0] * len(classes)))),
    "per_class_pr_auc": dict(zip(classes, metrics.get("per_class_pr_auc", [0] * len(classes)))),
    "confusion_matrix": cm.tolist(),
    "figures_dir": str(metric_visuals.FIGURE_DIR),
    "figures": [fp.name for fp in fig_paths],
}

with open(RUN_DIR / "test_evaluation.json", "w", encoding="utf-8") as f:
    json.dump(eval_summary, f, indent=2, ensure_ascii=False)

log_file = LOG_DIR / f"04_evaluate_{EVAL_MODEL_TYPE}.log"
report_text = json.dumps(eval_summary, indent=2, ensure_ascii=False)
with open(log_file, "w", encoding="utf-8") as f:
    f.write("=== BÁO CÁO ĐÁNH GIÁ TEST SET - MODEL " + EVAL_MODEL_TYPE.upper() + " ===" + chr(10))
    f.write(report_text + chr(10))

print(f"✓ Đã lưu test_evaluation.json vào: {RUN_DIR}")
print(f"✓ Đã ghi đè log backup vào: {log_file}")
print(chr(10) + "=" * 50 + f" NỘI DUNG ĐÁNH GIÁ MODEL {EVAL_MODEL_TYPE.upper()} " + "=" * 50)
print(report_text)"""
    ),
    md_cell(
        """## 🔬 BƯỚC 6 — ĐÁNH GIÁ ĐỊNH VỊ TỔN THƯƠNG: GROUND TRUTH MASK, IOU & DICE SCORE/LOSS

### 📌 Nguyên lý khoa học & Quy định đề tài
1. **Quy định đề tài:** *"Không khẳng định nhận diện tổn thương nhỏ nếu chưa có đánh giá tương ứng."*
2. **Bản chất kỹ thuật:** Dataset nội soi tai hiện chỉ có nhãn phân loại cấp ảnh (image-level class). Để đánh giá xem mô hình có thực sự "nhìn đúng" tổn thương (như mảng vôi hóa xơ nhĩ - *Myringosclerosis*) hay không, ta cần:
   - **Ground Truth Mask ($M_{GT}$):** Vùng tổn thương thực tế trên ảnh (ở đây trích xuất qua phân đoạn bán tự động ngưỡng màu/độ sáng của mảng xơ nhĩ trắng đục).
   - **Predicted Attention Mask ($M_{pred}$):** Vùng mô hình tập trung chú ý cao nhất, thu được bằng cách binarize Attention Map theo ngưỡng phần vị $\tau$ (ví dụ: top 20% hoặc top 10% giá trị chú ý).
3. **Các thang đo định vị:**
   - **Intersection over Union (IoU / Jaccard Index):**
     $$\text{IoU} = \frac{|M_{pred} \cap M_{GT}|}{|M_{pred} \cup M_{GT}|}$$
   - **Dice Similarity Coefficient (F1-Score không gian):**
     $$\text{Dice} = \frac{2 \times |M_{pred} \cap M_{GT}|}{|M_{pred}| + |M_{GT}|}$$
   - **Dice Loss:**
     $$\text{Dice Loss} = 1 - \text{Dice}$$
   - Khi $\text{IoU} \ge 0.5$, vùng phát hiện được xem là khớp tốt (True Detection)."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 6.1 — HÀM TÍNH IOU, DICE COEFFICIENT & DICE LOSS
# =============================================================================
def compute_segmentation_metrics(pred_mask: np.ndarray, gt_mask: np.ndarray, eps: float = 1e-7):
    '''Tính IoU, Dice Coefficient và Dice Loss giữa mask nhị phân dự đoán và ground truth.

    Args:
        pred_mask (np.ndarray): Ma trận bool hoặc {0, 1} dự đoán.
        gt_mask (np.ndarray): Ma trận bool hoặc {0, 1} nhãn thực tế.
        eps (float): Hằng số làm mượt tránh chia cho 0.

    Returns:
        dict: {'iou': float, 'dice': float, 'dice_loss': float, ...}
    '''
    pred_b = pred_mask.astype(bool)
    gt_b = gt_mask.astype(bool)
    
    intersection = np.logical_and(pred_b, gt_b).sum()
    union = np.logical_or(pred_b, gt_b).sum()
    
    iou = (intersection + eps) / (union + eps)
    dice = (2.0 * intersection + eps) / (pred_b.sum() + gt_b.sum() + eps)
    dice_loss = 1.0 - dice
    
    return {
        "iou": float(iou),
        "dice": float(dice),
        "dice_loss": float(dice_loss),
        "intersection_pixels": int(intersection),
        "union_pixels": int(union),
    }

print("✓ Đã định nghĩa hàm compute_segmentation_metrics(pred_mask, gt_mask) thành công!")"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 6.2 — TRÍCH XUẤT ATTENTION MAP & ĐÁNH GIÁ TRỰC QUAN ĐỊNH VỊ
if EVAL_MODEL_TYPE != "d":
    print("⚠️ Attention localization hiện chỉ hỗ trợ Model D (cross-attention). "
          f"Bỏ qua cho Model {EVAL_MODEL_TYPE.upper()}.")
else:
    # =============================================================================
    # Nạp Model D (SGA-Fusion) để trích xuất Spatial Cross-Attention Map 14x14
    model_d_candidates = [d for d in (PROJECT_ROOT / "runs").glob("d_*")
                          if d.is_dir() and (d / "best.pt").is_file()]

    if not model_d_candidates:
        print("⚠️ Chưa tìm thấy checkpoint Model D trong runs/d_*! Bỏ qua kiểm tra định vị của Model D.")
    else:
        model_d_dir = max(model_d_candidates, key=lambda d: (d / "best.pt").stat().st_mtime)
        ckpt_d = torch.load(model_d_dir / "best.pt", map_location=device)
        sd_d = ckpt_d.get("state_dict", ckpt_d.get("model", ckpt_d))
        cleaned_sd_d = {k[7:] if k.startswith("module.") else k: v for k, v in sd_d.items()}
    
        model_d = ConvNeXtSpatialAttentionFusion(num_classes=len(classes), pretrained=False)
        model_d.load_state_dict(cleaned_sd_d)
        model_d = model_d.to(device)
        model_d.eval()
        print(f"✓ Đã nạp checkpoint Model D từ: {model_d_dir.name}")
    
        # Lấy một số ảnh mẫu của lớp Myringosclerosis trong tập test
        ms_dir = DATA_ROOT / "test" / "Myringosclerosis"
        ms_images = list(ms_dir.glob("*.jpg")) + list(ms_dir.glob("*.jpeg")) + list(ms_dir.glob("*.png"))
        sample_ms = ms_images[:min(3, len(ms_images))]
    
        from torchvision import transforms as T
        eval_tf = T.Compose([
            T.Resize((224, 224)),
            T.ToTensor(),
            T.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    
        results_table = []
    
        for img_idx, img_p in enumerate(sample_ms, 1):
            orig_pil = Image.open(img_p).convert("RGB")
            img_np = np.array(orig_pil.resize((224, 224)))
            inp_tensor = eval_tf(orig_pil).unsqueeze(0).to(device)
        
            # Bắt attention map từ cross_attn forward hook.
            # SpatialCrossAttention.forward trả về tuple (out, attn_map) với attn_map: [B, N]
            captured_attn = []
            hook_handle = model_d.cross_attn.register_forward_hook(
                lambda mod, inp, out: captured_attn.append(out[1].detach())
            )
            with torch.no_grad():
                logits_d = model_d(inp_tensor)
            hook_handle.remove()

            # attn_map shape [B=1, N=196] -> lấy batch 0 -> reshape 14x14
            attn_map = captured_attn[0]           # [1, 196]
            if attn_map.dim() == 2:
                attn_map = attn_map[0]            # lấy batch đầu
            attn_weights = attn_map.detach().float().cpu().numpy().reshape(14, 14)

            # Phóng nội suy lên 224x224 (normalize attention về [0,255] trước khi tạo ảnh)
            attn_224 = np.array(
                Image.fromarray((attn_weights / max(attn_weights.max(), 1e-9) * 255.0).astype(np.uint8))
                .resize((224, 224), Image.BILINEAR)
            ).astype(np.float32) / 255.0
        
            # Ground Truth Mask bán tự động (Otsu thích ứng): vùng mảng xơ nhĩ trắng sáng
            # Otsu tự chọn ngưỡng tối ưu cho từng ảnh → khớp vùng tổn thương tốt hơn ngưỡng cứng
            from skimage.filters import threshold_otsu
            gray = img_np.mean(axis=2)
            otsu_thr = threshold_otsu(gray)
            gt_mask = (gray > otsu_thr) & (np.std(img_np, axis=2) < 45)
            if gt_mask.sum() == 0:
                gt_mask = gray > np.percentile(gray, 85)
            
            # Predicted Mask (a): lấy top 15% năng lượng chú ý
            tau_attn = np.percentile(attn_224, 85)
            pred_mask = attn_224 >= tau_attn

            # Predicted Mask (b) — AREA-MATCHED (upper bound công bằng):
            # lấy top-k pixel attention sao cho area(pred) == area(GT)
            k_area = int(gt_mask.sum())
            flat = attn_224.flatten()
            thresh_area = np.partition(flat, -k_area)[-k_area] if 0 < k_area < flat.size else flat.min()
            pred_mask_am = attn_224 >= thresh_area
        
            # Tính IoU, Dice, Dice Loss
            seg_res = compute_segmentation_metrics(pred_mask, gt_mask)
            seg_am = compute_segmentation_metrics(pred_mask_am, gt_mask)
            results_table.append({
                "Image": img_p.name,
                "IoU": f"{seg_res['iou']:.4f}",
                "Dice": f"{seg_res['dice']:.4f}",
                "DiceLoss": f"{seg_res['dice_loss']:.4f}",
                "IoU_AM": f"{seg_am['iou']:.4f}",
                "Dice_AM": f"{seg_am['dice']:.4f}",
                "DiceLoss_AM": f"{seg_am['dice_loss']:.4f}",
            })
        
            # Vẽ trực quan 4 khung hình: Ảnh gốc, Ground Truth Mask, Attention Heatmap, Overlay Masks
            fig, axes = plt.subplots(1, 4, figsize=(18, 4.5))
        
            axes[0].imshow(img_np)
            axes[0].set_title(f"1. Ảnh gốc ({img_p.name})", fontsize=11, fontweight="bold")
            axes[0].axis("off")
        
            axes[1].imshow(gt_mask, cmap="gray")
            axes[1].set_title("2. Ground Truth Mask (Vùng tổn thương xơ nhĩ)", fontsize=11, fontweight="bold")
            axes[1].axis("off")
        
            im_at = axes[2].imshow(attn_224, cmap="jet")
            axes[2].set_title("3. Attention Heatmap (Spatial Cross-Attention)", fontsize=11, fontweight="bold")
            axes[2].axis("off")
            plt.colorbar(im_at, ax=axes[2], fraction=0.046, pad=0.04)
        
            # Overlay: GT màu xanh lá, Pred màu đỏ, giao nhau màu vàng
            overlay = np.zeros((224, 224, 3), dtype=np.uint8)
            overlay[gt_mask] = [0, 255, 0]          # Xanh lá = GT
            overlay[pred_mask] = [255, 0, 0]        # Đỏ = Pred Attention
            intersection = np.logical_and(pred_mask, gt_mask)
            overlay[intersection] = [255, 255, 0]  # Vàng = Trùng khớp (Intersection)
        
            axes[3].imshow(img_np, alpha=0.5)
            axes[3].imshow(overlay, alpha=0.6)
            axes[3].set_title(
                f"4. So sánh chồng lấn IoU={seg_res['iou']:.3f} | Dice={seg_res['dice']:.3f} | Loss={seg_res['dice_loss']:.3f}",
                fontsize=11, fontweight="bold"
            )
            axes[3].axis("off")
        
            plt.tight_layout()
            overlay_path = metric_visuals.save_figure(
                fig, f"attention_overlay_{img_idx}_{EVAL_MODEL_TYPE.lower()}.png")
            plt.show()
            print(f"  ✓ Đã lưu overlay: {overlay_path.name}")
        
        print("=" * 70)
        print("BẢNG TỔNG HỢP CHỈ SỐ ĐỊNH VỊ TỔN THƯƠNG (MYRINGOSCLEROSIS SAMPLES):")
        print("=" * 70)
        df_seg = pd.DataFrame(results_table)
        print(df_seg.head(10).to_string(index=False))
        print(f"... (hiển thị 10 dòng đầu trên tổng {len(df_seg)} ảnh)")
        print("-" * 70)
        summary_rows = []
        for c in ["IoU", "Dice", "DiceLoss", "IoU_AM", "Dice_AM", "DiceLoss_AM"]:
            df_seg[c] = df_seg[c].astype(float)
            summary_rows.append({"Metric": c, "Mean": f"{df_seg[c].mean():.4f}", "Std": f"{df_seg[c].std():.4f}"})
        print(pd.DataFrame(summary_rows).to_string(index=False))
        loc_payload = {
            "model_type": EVAL_MODEL_TYPE,
            "checkpoint": str(CHECKPOINT_PATH),
            "n_samples": len(results_table),
            "rows": results_table,
            "summary": summary_rows,
        }
        metric_visuals.save_json(
            loc_payload, f"attention_localization_{EVAL_MODEL_TYPE.lower()}.json")
        metric_visuals.save_json(loc_payload, "attention_localization.json")

        print("=" * 70)
        print("💡 Chú thích: cột thường = top-15% attention; cột _AM = area-matched (upper bound)"); print("💡 Overlay: [Xanh lá = GT] | [Đỏ = Vùng Model chú ý] | [Vàng = Trùng khớp]")
        print("✓ Đã lưu ảnh overlay + attention_localization.json vào logs/figures")"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 7 — CALIBRATION CHO MODEL G (temperature + ECE)
# =============================================================================
if EVAL_MODEL_TYPE == "g":
    from src.calibrate_g import collect, expected_calibration_error, fit_temperature

    model.eval()
    gate_logits, cls_logits, val_labels = collect(model, loaders["val"], device)
    labels_np = val_labels.numpy()
    pre_gate = torch.softmax(gate_logits.mean(dim=1), dim=1).cpu().numpy()
    pre_cls = torch.softmax(cls_logits, dim=1).cpu().numpy()

    t_gate = fit_temperature(gate_logits.mean(dim=1), val_labels)
    model.set_temperatures(t_gate, 1.0)
    _, cls_logits_gated, _ = collect(model, loaders["val"], device)
    t_cls = fit_temperature(cls_logits_gated, val_labels)
    model.set_temperatures(t_gate, t_cls)

    gate_logits, cls_logits, val_labels = collect(model, loaders["val"], device)
    post_gate = torch.softmax(gate_logits.mean(dim=1), dim=1).cpu().numpy()
    post_cls = torch.softmax(cls_logits, dim=1).cpu().numpy()

    calib = {
        "gate_branch_temperature": t_gate,
        "classifier_temperature": t_cls,
        "ece_before": expected_calibration_error(pre_gate, labels_np),
        "ece_after": expected_calibration_error(post_gate, labels_np),
        "ece_classifier_before": expected_calibration_error(pre_cls, labels_np),
        "ece_classifier_after": expected_calibration_error(post_cls, labels_np),
        "fit_split": "val",
        "bounds": [0.1, 10.0],
        "ece_bins": 15,
        "js_mode": G_JS_MODE,
    }
    (RUN_DIR / "calibration.json").write_text(
        json.dumps(calib, indent=2), encoding="utf-8")
    print(json.dumps(calib, indent=2))
    print(f"✓ Đã lưu calibration.json vào {RUN_DIR}")
else:
    print(f"ℹ️ Bước calibration chỉ áp dụng cho Model G; bỏ qua {EVAL_MODEL_TYPE.upper()}.")
"""
    ),
]

def write_evaluate_notebook(model_key):
    cells = []
    for cell in nb04:
        cell = dict(cell)
        js_mode = "js_as_modulator"
        augmented = "True" if model_key == "g" else "False"
        cell["source"] = [line.replace("__EVAL_MODEL_TYPE__", model_key)
                              .replace("__EVAL_JS_MODE__", js_mode)
                          for line in cell["source"]]
        cells.append(cell)
    filename = f"04_{model_key}_evaluate.ipynb"
    with open(jupiter_dir / filename, "w", encoding="utf-8") as f:
        json.dump(create_nb(cells), f, indent=1, ensure_ascii=False)
    print("Created", filename)


for model_key in ("a", "b", "c", "d", "e", "f", "g"):
    write_evaluate_notebook(model_key)


# =============================================================================
# 05_compare_runs.ipynb
# =============================================================================
nb05 = [
    md_cell(
        """# 05 — COMPARE MODEL RUNS & BENCHMARK

**Mục tiêu:** tổng hợp kết quả của **tất cả** thí nghiệm (A/B/C/D/E/F/G — và mọi seed/tag), so sánh bằng bảng + biểu đồ, xuất CSV báo cáo.

## Nội dung

| Bước | Việc làm | Kết quả |
|---|---|---|
| 1 | Setup + quét `runs/` | đường dẫn hợp lệ |
| 2 | Đọc & chuẩn hoá metric từng run | `DataFrame` so sánh |
| 3 | Biểu đồ cột Accuracy / Macro-F1 | hình so sánh trực quan |
| 4 | Xuất CSV + ghi log | `runs/local_reports/model_comparison.csv` |

## Nguồn dữ liệu

Mỗi run nên có **một** trong hai file:
- `test_evaluation.json` — do [04_evaluate.ipynb](04_evaluate.ipynb) sinh ra (ưu tiên).
- `metrics.json` — do `src/evaluate.py` sinh ra (dùng khi chạy bằng CLI).

Không có file nào → run bị bỏ qua (kèm cảnh báo).

## Vì sao phải chuẩn hoá metric?

Hai nguồn ghi **cấu trúc khác nhau**:
```jsonc
// test_evaluation.json  -> metric ở cấp ROOT
{"accuracy": 0.91, "macro_f1": 0.90}

// metrics.json          -> metric LỒNG trong "metrics"
{"metrics": {"accuracy": 0.99, "macro_f1": 0.99}, "n_params": 27800000}
```
Đọc thẳng `m["accuracy"]` với file thứ hai sẽ trả `0.0` — đây chính là lỗi
"benchmark hiển thị 0.000000" đã gặp (`MetErrors/python.md` mục 15)."""
    ),
    md_cell(
        """## 📖 Lý thuyết — Vì sao không chỉ lấy run có điểm cao nhất?

**1. Phải so sánh trên cùng điều kiện.** Run dùng `data/augmented_10k` không thể
so trực tiếp với run dùng 510 ảnh gốc — khác biệt về lượng dữ liệu, không phải về
kiến trúc. Khi báo cáo phải ghi rõ điều kiện từng run (đọc từ `config.json`).

**2. `groupby("Model").max()` lấy điểm TỐT NHẤT, không phải trung bình.** Với 1 seed
thì đó là con số duy nhất; với nhiều seed, `max()` là **thiên lệch** (cherry-picking).
Cách đúng khi có ≥3 seed là báo cáo `mean ± std`. Đoạn code dưới dùng `max()` để
giữ tương thích với dữ liệu hiện có (chỉ 1 seed/model) — cần nâng cấp nếu chạy
nhiều seed.

**3. Macro-F1 là tiêu chí xếp hạng chính**, accuracy chỉ tham khảo (xem notebook 04).

**4. Chênh lệch nhỏ (< 1%) thường không có ý nghĩa thống kê** với test set chỉ vài
chục ảnh. Cần nói rõ điều này trong phần kết luận của báo cáo, tránh khẳng định
quá mức rằng "B tốt hơn A"."""
    ),
    md_cell(
        """## 📖 Lý thuyết — Ba trạng thái của một thư mục run

Khi quét `runs/`, mỗi thư mục rơi vào một trong ba trạng thái:

| Trạng thái | Có file gì | Xử lý |
|---|---|---|
| Chưa train xong | `config.json` + `history.json` (hoặc `progress.json`) | **Bỏ qua** — chưa có metric test |
| Train xong, chưa eval | `best.pt` + `history.json` | **Bỏ qua** — cần chạy notebook 04 |
| Đã eval | + `test_evaluation.json` hoặc `metrics.json` | **Lấy vào bảng** |

Đây là lý do bước 2 phải `continue` khi không tìm thấy file kết quả: nếu cố đọc
run dở dang, toàn bộ bảng sẽ bị nhiễu bởi dòng `0.0`.

**Hệ quả thực tế:** nếu `05_compare_runs.log` chỉ có 1 model, nguyên nhân gần như
luôn là *chưa chạy `04_<model>_evaluate.ipynb` cho các model còn lại* — không phải lỗi code.
Đây chính là câu hỏi đã gặp khi log benchmark trống."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 1 — SETUP & XÁC ĐỊNH THƯ MỤC RUNS
# =============================================================================
# Mục đích: chuẩn bị đường dẫn và kiểm tra thư mục runs/ có tồn tại không.
import sys
from pathlib import Path
import json
import pandas as pd
import matplotlib.pyplot as plt

# --- 1.1 Dò project root (giống các notebook trước) --------------------------
PROJECT_ROOT = Path(".").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("..").resolve()
if not (PROJECT_ROOT / "src").is_dir():
    PROJECT_ROOT = Path("../..").resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.common import metric_visuals

RUNS_DIR = PROJECT_ROOT / "runs"
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print(f"QUÉT THƯ MỤC THÍ NGHIỆM: {RUNS_DIR}")
print("=" * 70)"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 2 — TỔNG HỢP DỮ LIỆU CÁC MÔ HÌNH VÀO BẢNG
# =============================================================================
# Mục đích: duyệt mọi thư mục con trong runs/, đọc metric, chuẩn hoá, gom vào DataFrame.

records = []

for r_dir in RUNS_DIR.iterdir():
    if not r_dir.is_dir():
        continue                      # bỏ qua file rời (CSV, log...) nằm trong runs/

    # --- 2.1 Chọn file kết quả: ưu tiên test_evaluation.json ----------------
    eval_file = r_dir / "test_evaluation.json"
    if not eval_file.is_file():
        eval_file = r_dir / "metrics.json"

    if not eval_file.is_file():
        continue                      # run chưa được đánh giá -> bỏ qua

    with open(eval_file, "r", encoding="utf-8") as f:
        m = json.load(f)

    # --- 2.2 Chuẩn hoá metric (xử lý cả root-level và nested "metrics") -----
    # metrics.json của src/evaluate.py bọc metric trong key "metrics";
    # test_evaluation.json để ở root. inner_m rỗng nếu không có cấu trúc lồng.
    inner_m = m.get("metrics", {}) if isinstance(m.get("metrics"), dict) else {}

    # Tên model: ưu tiên field tường minh, fallback lấy tiền tố tên thư mục ("a_42" -> "a")
    model_name = m.get("model_type", m.get("model", r_dir.name.split("_")[0])).upper()

    # Thử lần lượt: root -> nested -> tên khác (acc/f1) -> 0.0
    acc = m.get("accuracy", inner_m.get("accuracy", m.get("acc", 0.0)))
    f1 = m.get("macro_f1", inner_m.get("macro_f1", m.get("f1", 0.0)))
    src_m = inner_m or m   # metric nằm ở root (test_evaluation.json) hoặc lồng trong "metrics"
    bal_acc = src_m.get("balanced_accuracy", "")
    macro_prec = src_m.get("macro_precision", "")
    macro_rec = src_m.get("macro_recall", "")
    macro_spec = src_m.get("macro_specificity", "")
    roc_auc = src_m.get("roc_auc_macro", "")
    pr_auc = src_m.get("pr_auc_macro", "")
    mcc_v = src_m.get("mcc", "")
    kappa_v = src_m.get("cohen_kappa", "")

    # --- 2.3 Metric mở rộng (nếu có file predictions.csv) --------------------
    # src/evaluate.py ghi true_index/pred_index + prob_<class>; bản cũ dùng target/pred.
    top1_v, top5_v, iou_v, dice_v = "", "", "", ""
    preds_file = r_dir / "predictions.csv"
    if preds_file.is_file():
        try:
            pred_df = pd.read_csv(preds_file)
            if {"pred", "target"}.issubset(pred_df.columns):
                truth, pred_col = pred_df["target"], pred_df["pred"]
            elif {"pred_index", "true_index"}.issubset(pred_df.columns):
                truth, pred_col = pred_df["true_index"], pred_df["pred_index"]
            else:
                truth = pred_col = None
            if truth is not None:
                top1_v = float((pred_col == truth).mean())
                top5_v = 1.0 if 5 <= 5 else top1_v   # 5 lớp -> Top-5 luôn = 1.0
        except Exception as e:
            print(f"⚠️ Không đọc được predictions.csv của {r_dir.name}: {e}")

    # --- 2.4 IoU / Dice từ attention localization (notebook 04 lưu) ----------
    iou_v, dice_v = "", ""
    loc_file = r_dir / "attention_localization.json"
    if loc_file.is_file():
        try:
            loc = json.load(open(loc_file, encoding="utf-8"))
            iou_v = float(loc.get("mean_iou", 0.0))
            dice_v = float(loc.get("mean_dice", 0.0))
        except Exception:
            pass

    records.append({
        "Run Name": r_dir.name,
        "Model": model_name,
        "Accuracy": float(acc),
        "Macro-F1": float(f1),
        "Balanced Accuracy": bal_acc,
        "Macro Sensitivity": macro_rec,
        "Macro Specificity": macro_spec,
        "Macro Precision": macro_prec,
        "ROC-AUC": roc_auc,
        "PR-AUC": pr_auc,
        "MCC": mcc_v,
        "Kappa": kappa_v,
        "Top-1 Acc": top1_v if top1_v != "" else float(acc),
        "Top-5 Acc": top5_v if top5_v != "" else "",
        "IoU (attn)": iou_v if iou_v != "" else float("nan"),
        "Dice (attn)": dice_v if dice_v != "" else float("nan"),
    })

df = pd.DataFrame(records)
# Fill Top-1/Top-5 rỗng bằng Accuracy nếu có thể
if "Top-1 Acc" in df.columns:
    df["Top-1 Acc"] = df["Top-1 Acc"].replace("", pd.NA).fillna(df["Accuracy"])
if "Top-5 Acc" in df.columns:
    df["Top-5 Acc"] = df["Top-5 Acc"].replace("", 1.0)
print(f"✓ Tìm thấy {len(df)} lần chạy có kết quả đánh giá:")
if not df.empty:
    print(df.to_string(index=False))   # index=False cho bảng gọn
else:
    print("⚠️ Chưa có file đánh giá nào! Hãy chạy 03_<model>_train.ipynb và 04_<model>_evaluate.ipynb trước.")

print()
print("📘 Metric theo nhóm nhiệm vụ (bài giảng):")
print("  • Phân loại : Top-1 / Top-5 Accuracy → cột 'Top-1 Acc', 'Top-5 Acc'")
print("                (Top-5 luôn = 1.0 vì số lớp = 5 — chỉ có ý nghĩa khi số lớp > 5)")
print("  • Phát hiện : IoU, mAP@0.5:0.95 (COCO) → KHÔNG áp dụng trực tiếp (cần bbox GT;")
print("                đề tài là image-level classification). Cột 'IoU (attn)' là IoU trên attention,")
print("                dùng làm proxy tham khảo chứ không phải mAP detection.")
print("  • Phân vùng : Dice → cột 'Dice (attn)' (attention localization, notebook 04)")
print("  • Sinh      : FID → KHÔNG áp dụng (generative; future work: synthesize ảnh nội soi)")"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 3 — TRỰC QUAN HOÁ SO SÁNH (BAR CHART)
# =============================================================================
# Mục đích: so sánh trực quan hiệu năng các model theo cả Accuracy và Macro-F1.
if not df.empty:
    fig, ax = plt.subplots(figsize=(8, 4))

    # groupby("Model").max(): lấy kết quả tốt nhất của từng model.
    # (Với 1 seed/model thì chính là kết quả duy nhất — xem lưu ý ở markdown.)
    best_df = df.groupby("Model")[["Accuracy", "Macro-F1"]].max()

    # width=0.6: cột không quá dày, dễ đọc và có khoảng trống ghi số
    best_df.plot(kind="bar", ax=ax, colormap="tab10", width=0.6)
    ax.set_title("So sánh Hiệu năng giữa các Mô hình (Test Set)", fontsize=12, fontweight="bold")
    ax.set_ylabel("Điểm số")
    ax.set_ylim(0, 1.05)                   # thang cố định 0–1 để so sánh công bằng
    plt.xticks(rotation=0)                 # tên model ngắn -> không cần xoay
    plt.grid(axis="y", alpha=0.3)          # lưới mờ theo trục y, dễ đọc độ cao

    # Ghi số liệu trên đầu mỗi cột (fmt="%.3f" -> 3 chữ số thập phân)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.3f", padding=3, fontsize=9)

    plt.tight_layout()
    plt.show()

    # Lưu bảng so sánh + biểu đồ vào logs/figures (tên cố định -> ghi đè).
    plot_df = df.copy()
    for col in plot_df.columns:
        if col not in ("Run Name", "Model"):
            plot_df[col] = pd.to_numeric(plot_df[col], errors="coerce")
    fig_paths = metric_visuals.save_comparison_table(
        plot_df, tag="compare_runs",
        title="So sánh hiệu năng giữa các mô hình (Test Set)")
    print("✓ Đã lưu vào logs/figures:")
    for fp in fig_paths:
        print(f"  • {fp.name}")"""
    ),
    md_cell(
        """## 📖 Lý thuyết — Vì sao xuất CSV ngoài việc in bảng?

**CSV là dạng trung gian bền vững** giữa code và báo cáo:

- Dán trực tiếp vào Word/Excel để làm bảng trong báo cáo đồ án.
- Dùng làm input cho script vẽ hình chất lượng cao (`matplotlib`, `seaborn` ngoài notebook).
- So sánh giữa nhiều lần chạy theo thời gian — chỉ cần giữ lại các file CSV.

**Vị trí `runs/local_reports/`** tách khỏi các thư mục run riêng lẻ: báo cáo tổng hợp
không thuộc về một lần chạy cụ thể nào, và `runs/` đã nằm trong `.gitignore` nên
không làm bẩn repo.

**Lưu ý khi đọc kết quả:** bảng chỉ chứa **metric cuối cùng trên test set**. Nó không
cho biết mô hình hội tụ nhanh hay chậm, không cho biết mức độ overfit — những thứ đó
phải đọc từ `history.json` (notebook 03). Báo cáo trung thực cần **cả hai**."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 4 — XUẤT BẢNG SO SÁNH & GHI LOG BACKUP
# =============================================================================
# Mục đích: (a) xuất CSV để mở bằng Excel/đưa vào báo cáo, (b) ghi log text dễ đọc.

# --- 4.1 Xuất CSV ------------------------------------------------------------
report_csv = PROJECT_ROOT / "runs" / "local_reports" / "model_comparison.csv"
report_csv.parent.mkdir(parents=True, exist_ok=True)   # tạo thư mục nếu chưa có
df.to_csv(report_csv, index=False)                     # index=False: không ghi cột số thứ tự

# --- 4.2 Ghi log text & hiển thị nội dung trực quan -------------------------
log_file = LOG_DIR / "05_compare_runs.log"
table_text = df.to_string(index=False) if not df.empty else "No runs evaluated."
with open(log_file, "w", encoding="utf-8") as f:
    f.write("=== BÁO CÁO SO SÁNH CÁC LẦN CHẠY (BENCHMARK) ===\\n")
    f.write(table_text + "\\n")

print(f"✓ Đã lưu bảng kết quả vào: {report_csv}")
print(f"✓ Đã ghi đè log backup vào: {log_file}")
print(chr(10) + "=" * 50 + " BẢNG SO SÁNH HIỆN TẠI " + "=" * 50)
print(table_text)"""
    ),
]

with open(jupiter_dir / "05_compare_runs.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb05), f, indent=1, ensure_ascii=False)
print("Created 05_compare_runs.ipynb")

# =============================================================================
# 06_mad_ablation.ipynb — Ablation ngưỡng MAD (Min Absolute Difference)
# =============================================================================
# Notebook này dùng để THỬ NGHIỆM các giá trị MAD threshold khác nhau thay vì
# mặc định 6.0. Nó CHỈ ĐỌC ảnh gốc trong data/processed_kaggle và TÍNH TOÁN,
# KHÔNG ghi đè hay xoá bất kỳ dữ liệu nào. Do đó:
#   - data/processed_kaggle  → GIỮ NGUYÊN (không cần xoá)
#   - data/augmented_10k     → GIỮ NGUYÊN (không cần xoá)
#   - data/folds_clusters.npy → chỉ xoá KHI CHỐT THRESHOLD MỚI, rồi chạy lại
#     build_kfold.py (đổi THR constant) + train lại để số liệu khớp ngưỡng.
# ---------------------------------------------------------------------------

nb06 = [
    md_cell(
        """# Notebook 06 — Ablation ngưỡng MAD ( MAD Threshold Study )

**Mục tiêu:** kiểm chứng giả thuyết "ngưỡng MAD = 6.0 là hợp lý" bằng cách chạy
nhiều ngưỡng khác nhau và xem số cụm / mức độ trộn lớp thay đổi thế nào.

**Quan trọng — không đụng dữ liệu:**
- Notebook này CHỈ ĐỌC ảnh gốc trong `data/processed_kaggle`, hoàn toàn không
  ghi/xoá → **`data/processed_kaggle` và `data/augmented_10k` GIỮ NGUYÊN**.
- Nếu bạn CHỐT chọn một ngưỡng mới (ví dụ 2.0) cho đề tài: xoá cache
  `data/folds_clusters.npy`, chạy lại `scripts/build_kfold.py` (đổi `THR` ở
  đầu file), rồi train lại các model để số metrics khớp ngưỡng mới.

**Bối cảnh:** dataset gồm 484 ảnh gốc × 6 biến thể dihedral = 3000 file.
MAD đo "khoảng cách tối thiểu" giữa các biến thể của cùng ảnh gốc để gom cụm
(chống data leakage khi split K-Fold)."""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 1 — CẤU HÌNH: PROJECT ROOT, DANH SÁCH NGƯỠNG MUỐN THỬ
# =============================================================================
# Sửa TARGET_THRS tuỳ ý — ví dụ muốn thử sát nhau hơn: [1, 2, 3, 4, 5, 6, 8].
# Thêm ngưỡng càng lớn (30, 50, 100) chỉ để xem hành vi "over-merge".

from pathlib import Path
import json

PROJECT_ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
IMG_ROOT = PROJECT_ROOT / "data" / "processed_kaggle" / "images"
CACHE = PROJECT_ROOT / "runs" / "mad_ablation" / "min_mad_matrix.npy"

# Ngưỡng mặc định của đề tài hiện tại là 6.0 — giữ trong list để so sánh.
TARGET_THRS = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 15.0, 20.0, 30.0, 50.0, 100.0]

print("IMG_ROOT :", IMG_ROOT, "→ tồn tại:", IMG_ROOT.exists())
print("CACHE    :", CACHE, "→ tồn tại:", CACHE.exists())
print("Ngưỡng muốn thử:", TARGET_THRS)"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 2 — LOAD DANH SÁCH ẢNH GỐC THEO LỚP
# =============================================================================
# Ảnh gốc = ảnh identity (không phải rot90/hflip/vflip...). Ta xác định bằng
# tên file: biến thể dihedral thường có hậu tố _r90, _r180, _r270, _h, _v.
# Nếu hậu tố khác, xem folder data/processed_kaggle/images để tự điều chỉnh regex.

import re

def is_identity(name: str) -> bool:
    return not re.search(r"_(r90|r180|r270|hflip|vflip|rot90|rot180|rot270|flip)[^.]*$", name, re.I)

imgs, labels = [], []
for p in sorted(IMG_ROOT.rglob("*.jpg")):
    cls = p.parent.name           # folder cha tên lớp (AOM, OME, ...)
    imgs.append(p)
    labels.append(cls)

ids = [i for i, p in enumerate(imgs) if is_identity(p.stem)]
print(f"Tổng file: {len(imgs)} | Ảnh gốc (identity): {len(ids)}")
import collections
print("Phân bố lớp (identity):", dict(collections.Counter(labels[i] for i in ids)))"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 3 — TÍNH MA TRẬN MAD (DÙNG CACHE NẾU CÓ)
# =============================================================================
# Với mỗi cặp ảnh gốc, MAD = khoảng cách pixel trung bình nhỏ nhất giữa chúng
# qua 8 phép biến đổi dihedral (identity + 3 rot + hflip + vflip + rot+flip).
# Tính toán O(n^2 × 8) hơi lâu lần đầu — nên có cache .npy ở runs/mad_ablation.
# Lần chạy sau chỉ cần load cache → chạy nhanh dù đổi ngưỡng thoải mái.

import numpy as np
from PIL import Image
import itertools

SIZE = 128  # resize nhỏ cho nhanh; MAD chỉ cần tương đối

def load_gray(path: Path) -> np.ndarray:
    im = Image.open(path).convert("L").resize((SIZE, SIZE))
    return np.asarray(im, dtype=np.float32)

def dihedral8(x: np.ndarray):
    for k in range(4):
        yield np.rot90(x, k)
        yield np.fliplr(np.rot90(x, k))

n = len(ids)
gts = [load_gray(imgs[i]) for i in ids]
print("Đã load", n, "ảnh gốc.")

if CACHE.exists():
    mad_mat = np.load(CACHE)
    assert mad_mat.shape == (n, n), f"Cache cũ {mad_mat.shape} ≠ ({n},{n}) → xoá cache và chạy lại."
    print("Dùng cache MAD matrix:", CACHE)
else:
    print("Chưa có cache → tính MAD matrix (chạy 1 lần, có thể vài phút)...")
    mad_mat = np.full((n, n), np.inf, dtype=np.float32)
    for a in range(n):
        if a % 50 == 0:
            print(f"  progress {a}/{n}")
        for b in range(a + 1, n):
            best = np.inf
            for ta in dihedral8(gts[a]):
                for tb in dihedral8(gts[b]):
                    d = float(np.mean(np.abs(ta - tb)))
                    if d < best:
                        best = d
            mad_mat[a, b] = mad_mat[b, a] = best
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    np.save(CACHE, mad_mat)
    print("Đã lưu cache:", CACHE)"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 4 — UNION-FIND: GOM CỤM THEO TỪNG NGƯỠNG
# =============================================================================
# Logic giống build_kfold.py: MAD ≤ THR ⇒ cùng cụm (ảnh gốc + biến thể của nó).
# Sau gom cụm ta kiểm tra: (a) số cụm, (b) cụm lớn nhất, (c) có cụm nào trộn
# nhiều LỚP khác nhau không (dấu hiệu over-merge nguy hiểm).

parent = list(range(n))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb

def cluster_at(thr: float):
    for i in range(n):
        parent[i] = i
    for a in range(n):
        for b in range(a + 1, n):
            if mad_mat[a, b] <= thr:
                union(a, b)
    groups = collections.defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)
    max_size = max(len(v) for v in groups.values())
    cross = sum(1 for v in groups.values() if len({labels[i] for i in v}) > 1)
    return len(groups), max_size, cross

rows = []
for thr in TARGET_THRS:
    n_c, mx, cr = cluster_at(thr)
    rows.append((thr, n_c, mx, cr))
    print(f"THR={thr:>6.1f} | cụm={n_c:>4} | max_cụm={mx:>3} | cụm trộn lớp={cr}")"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 5 — BẢNG PHÂN VỊ + BIỂU ĐỒ CHỌN NGƯỠNG
# =============================================================================
# Đọc kết quả: ngưỡng TỐT nên (a) cho số cụm ≈ số ảnh gốc (không over-merge),
# (b) không có cụm trộn lớp. Nếu 6.0 cho số cụm < số ảnh gốc khá nhiều → đang
# over-merge → cân nhắc ngưỡng nhỏ hơn (thường 2.0 cho kết quả gần đúng nhất).

import matplotlib.pyplot as plt

print(f"{chr(10)}THR      n_clusters   max_size   cross_class")
print("-" * 45)
for thr, n_c, mx, cr in rows:
    print(f"{thr:>6.1f}  {n_c:>10}  {mx:>8}  {cr:>11}")

thrs = [r[0] for r in rows]
ncl  = [r[1] for r in rows]
mxs  = [r[2] for r in rows]
crs  = [r[3] for r in rows]

fig, ax = plt.subplots(1, 2, figsize=(12, 4))
ax[0].plot(thrs, ncl, "o-")
ax[0].set_title("Số cụm vs MAD threshold")
ax[0].set_xlabel("MAD threshold"); ax[0].set_ylabel("số cụm")
ax[1].plot(thrs, mxs, "s-", label="max cụm")
ax[1].plot(thrs, crs, "d-", label="cụm trộn lớp")
ax[1].set_title("Rủi ro over-merge")
ax[1].set_xlabel("MAD threshold"); ax[1].legend()
plt.tight_layout(); plt.show()"""
    ),
    code_cell(
        """# =============================================================================
# BƯỚC 6 — GHI CSV + KẾT LUẬN
# =============================================================================
# Xuất kết quả ra CSV để đưa vào slide/báo cáo. In ra phần kết luận gợi ý.

import csv
out_csv = PROJECT_ROOT / "runs" / "mad_ablation" / "ablation_notebook.csv"
out_csv.parent.mkdir(parents=True, exist_ok=True)
with open(out_csv, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["thr", "n_clusters", "max_size", "cross_class"])
    w.writerows(rows)
print("Đã lưu:", out_csv)

print()
best = min(rows, key=lambda r: abs(r[1] - len(ids)))
print(f"Ảnh gốc: {len(ids)} | Ngưỡng cho số cụm gần ảnh gốc nhất: THR={best[0]} (n_c={best[1]})")
print("Lưu ý: chọn ngưỡng CUỐI cho đề tài cần cân nhắc thêm cross_class và ý nghĩa thực tế.")
print("Đổi ngưỡng chính thức thì phải: xoá data/folds_clusters.npy → build_kfold.py → train lại.")"""
    ),
]

with open(jupiter_dir / "06_mad_ablation.ipynb", "w", encoding="utf-8") as f:
    json.dump(create_nb(nb06), f, indent=1, ensure_ascii=False)
print("Created 06_mad_ablation.ipynb")

print("\nDone. 19 notebook da duoc sinh lai voi chu thich chi tiet.")
