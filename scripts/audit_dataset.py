"""Audit dataset cho đồ án ConvNeXt-Tiny multi-scale fusion (IT252DLNA).

Chạy: python scripts/audit_dataset.py
Xuất: docs/Project/Audit/dataset_audit.md
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

# console Windows (cp1252) không in được tiếng Việt — ép UTF-8
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "datasets" / "FigShare" / "data" / "Datos"
ENT = ROOT / "datasets" / "Challenge@VNUHCM-US"
OUT = ROOT / "docs" / "Project" / "Audit" / "dataset_audit.md"


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def dhash(p: Path, size: int = 8) -> int:
    im = Image.open(p).convert("L").resize((size + 1, size), Image.LANCZOS)
    px = list(im.getdata())
    bits = 0
    for r in range(size):
        row = px[r * (size + 1):(r + 1) * (size + 1)]
        for c in range(size):
            bits = (bits << 1) | (1 if row[c] < row[c + 1] else 0)
    return bits


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def audit_figshare(lines: list[str]) -> dict:
    rows = []
    for split in sorted(os.listdir(FIG)):
        for cls in sorted(os.listdir(FIG / split)):
            for f in sorted(os.listdir(FIG / split / cls)):
                p = FIG / split / cls / f
                with Image.open(p) as im:
                    w, h = im.size
                    mode = im.mode
                rows.append(
                    {"path": p, "split": split, "cls": cls, "file": f,
                     "md5": md5(p), "size": (w, h), "mode": mode}
                )

    lines.append("## 1. Ear Imagery Database (Figshare 11886630)\n")
    lines.append(f"- Tổng file: **{len(rows)}**")
    lines.append(f"- Số ảnh duy nhất (MD5): **{len({r['md5'] for r in rows})}**")
    lines.append(f"- Kích thước ảnh: {dict(Counter(r['size'] for r in rows))}")
    lines.append(f"- Mode màu: {dict(Counter(r['mode'] for r in rows))}\n")

    lines.append("### Phân bố lớp (theo split có sẵn)\n")
    lines.append("| Lớp | Training-validation | Testing | Tổng |")
    lines.append("|---|---|---|---|")
    classes = sorted({r["cls"] for r in rows})
    for c in classes:
        tr = sum(1 for r in rows if r["cls"] == c and r["split"] == "Training-validation")
        te = sum(1 for r in rows if r["cls"] == c and r["split"] == "Testing")
        lines.append(f"| {c} | {tr} | {te} | {tr + te} |")
    lines.append("")

    by_md5 = defaultdict(list)
    for r in rows:
        by_md5[r["md5"]].append(r)
    exact_dups = {k: v for k, v in by_md5.items() if len(v) > 1}
    cross = [v for v in exact_dups.values() if len({x["split"] for x in v}) > 1]
    cross_test = sum(1 for v in cross for x in v if x["split"] == "Testing")

    lines.append("### Trùng lặp chính xác (MD5)\n")
    lines.append(f"- Nhóm trùng: **{len(exact_dups)}**")
    lines.append(f"- Nhóm trùng **xuyên split** (leak train↔test): **{len(cross)}**")
    lines.append(f"- Số ảnh **test** bị leak sang train-val: **{cross_test}** / 160 test")
    lines.append(f"- Số ảnh duy nhất sau dedupe: **{len(by_md5)}**")
    if cross:
        lines.append(f"- Phân bố lớp trong các nhóm leak: {dict(Counter(v[0]['cls'] for v in cross))}")
    lines.append("")

    # near-duplicate toàn cục bằng dHash (chỉ 880 ảnh -> O(n^2) ổn)
    hashes = [(r, dhash(r["path"])) for r in rows]
    near_pairs = []
    for i in range(len(hashes)):
        ri, hi = hashes[i]
        for j in range(i + 1, len(hashes)):
            rj, hj = hashes[j]
            if ri["md5"] == rj["md5"]:
                continue
            d = hamming(hi, hj)
            if d <= 6:
                near_pairs.append((d, ri, rj))
    near_cross = [p for p in near_pairs if p[1]["split"] != p[2]["split"]]
    lines.append("### Trùng lặp gần (dHash, Hamming ≤ 6)\n")
    lines.append(f"- Cặp gần trùng (khác MD5): **{len(near_pairs)}**")
    lines.append(f"- Trong đó **xuyên split**: **{len(near_cross)}**")
    for d, a, b in sorted(near_pairs, key=lambda x: x[0])[:8]:
        lines.append(f"  - d={d}: {a['split']}/{a['cls']}/{a['file']} ↔ {b['split']}/{b['cls']}/{b['file']}")
    lines.append("")

    return {
        "total": len(rows),
        "unique": len(by_md5),
        "exact_dup_groups": len(exact_dups),
        "cross_split_groups": len(cross),
        "cross_split_test_images": cross_test,
        "near_pairs": len(near_pairs),
        "near_cross": len(near_cross),
        "per_class_unique": dict(Counter(r["cls"] for r in rows if len(by_md5[r["md5"]]) == 1 or by_md5[r["md5"]][0] is r)),
    }


def audit_entrep(lines: list[str]) -> dict:
    data = json.loads((ENT / "data" / "data.json").read_text(encoding="utf-8"))
    imgs = {p.name.lower() for p in (ENT / "data" / "images").iterdir() if p.is_file()}
    paths = [d["Path"].lower() for d in data]
    missing = [p for p in paths if p not in imgs]
    lines.append("## 2. ENTRep / Challenge@VNUHCM-US (bản public tải về)\n")
    lines.append(f"- Bản ghi trong data.json: **{len(data)}**")
    lines.append(f"- Ảnh có trên đĩa: **{len(imgs)}**")
    lines.append(f"- Bản ghi thiếu ảnh: **{len(missing)}**")
    lines.append(f"- Trường dữ liệu: `{', '.join(sorted(data[0].keys()))}`")
    lines.append(f"- Nhãn `Classification` (vị trí giải phẫu): {dict(Counter(d['Classification'] for d in data))}")
    lines.append(f"- Nhãn `Type`: {dict(Counter(d['Type'] for d in data))}\n")
    ear = [d for d in data if str(d["Classification"]).startswith("ear")]
    lines.append(f"- Ảnh **vùng tai**: **{len(ear)}** — nhãn bệnh: {dict(Counter(d['Type'] for d in ear))}")
    lines.append("- Kết luận: chỉ có nhãn vị trí giải phẫu + abnormal/normal, "
                 "**không có nhãn 4 bệnh tai** → không dùng trực tiếp cho Đề tài 6.\n")
    return {"rows": len(data), "images": len(imgs), "missing": len(missing), "ear": len(ear)}


def main() -> None:
    lines = ["# Dataset Audit — Đề tài 6 (ConvNeXt-Tiny + multi-scale fusion)\n",
             f"_Sinh tự động bởi `scripts/audit_dataset.py`_\n"]
    fig = audit_figshare(lines)
    ent = audit_entrep(lines)
    lines.append("## 3. Tóm tắt\n")
    lines.append("```json")
    lines.append(json.dumps({"figshare": fig, "entrep": ent}, ensure_ascii=False, indent=2))
    lines.append("```")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
