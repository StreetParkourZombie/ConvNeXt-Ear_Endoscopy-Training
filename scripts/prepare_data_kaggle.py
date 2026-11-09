"""Chuẩn bị dataset Kaggle "Otoscopic Image Dataset" cho Đề tài 6: dedupe + split không leak.

Nguồn: datasets/Kaggle/Otoscopic Image Dataset/<Class>/<img>.jpg  (5 lớp, 600 ảnh/lớp, 500x500)
Xử lý:
  1. Dedupe chính xác (MD5).
  2. Near-duplicate clustering (MAD thumbnail 64x64, union-find, ngưỡng 6.0) -> gộp frame video.
  3. Gán nhãn nhóm theo đa số; báo nhóm xung đột nhãn thay vì im lặng chọn 1.
  4. Split 70/15/15 tầng lớp THEO NHÓM (không leak train/val/test).

Chạy: python scripts/prepare_data_kaggle.py [--threshold 6.0] [--out data/processed_kaggle]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import random
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "datasets" / "Kaggle" / "Otoscopic Image Dataset"

TRAIN, VAL, TEST = "train", "val", "test"
CLASSES = ["Acute Otitis Media", "Cerumen Impaction", "Chronic Otitis Media",
           "Myringosclerosis", "Normal"]
SEED = 42
NEAR_THRESHOLD = 6.0


def thumb64(p: Path) -> np.ndarray:
    im = Image.open(p).convert("L").resize((64, 64), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32)


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--threshold", type=float, default=NEAR_THRESHOLD,
                    help="MAD threshold on 64x64 thumbnail (smaller is stricter)")
    ap.add_argument("--data-root", type=Path, default=SRC,
                    help="raw class-folder dataset root")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "processed_kaggle")
    return ap.parse_args()


def main() -> None:
    args = parse_args()
    src_dir: Path = args.data_root
    out_dir: Path = args.out
    imgdir = out_dir / "images"
    report = out_dir / "prepare_report.md"
    th = args.threshold

    random.seed(SEED)
    rng = np.random.default_rng(SEED)

    # ---- 1. thu thập + dedupe MD5
    rows = []
    by_md5: dict[str, list[int]] = defaultdict(list)
    for cls in CLASSES:
        for p in sorted((src_dir / cls).iterdir()):
            if not p.is_file():
                continue
            rows.append({"cls": cls, "path": p, "file": p.name})
            by_md5[md5(p)].append(len(rows) - 1)
    n_raw = len(rows)
    print("raw:", n_raw, "| md5 unique:", len(by_md5))

    keep = []
    dup_exact = 0
    for idxs in by_md5.values():
        keep.append(rows[idxs[0]])
        dup_exact += len(idxs) - 1
    print("sau dedupe MD5:", len(keep), "(bỏ", dup_exact, "bản trùng byte)")

    # ---- 2. near-dup clustering (union-find)
    feats = np.stack([thumb64(r["path"]) for r in keep]).reshape(len(keep), -1)
    n = len(keep)
    parent = list(range(n))
    size = [1] * n

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra == rb:
            return
        if size[ra] < size[rb]:
            ra, rb = rb, ra
        parent[rb] = ra
        size[ra] += size[rb]

    for i in range(n):
        fi = feats[i]
        for j in range(i + 1, n):
            if find(i) == find(j):
                continue
            if float(np.abs(fi - feats[j]).mean()) < th:
                union(i, j)

    groups: dict[int, list[int]] = defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)
    multi = [v for v in groups.values() if len(v) > 1]
    print(f"near-dup (MAD<{th}): {len(multi)} nhóm, {sum(len(v) for v in multi)} ảnh")

    # ---- 3. nhãn nhóm theo đa số + kiểm xung đột
    items = []
    conflicts = []
    for root, members in groups.items():
        cnt = Counter(keep[i]["cls"] for i in members)
        cls, cnt_top = cnt.most_common(1)[0]
        if len(cnt) > 1:
            conflicts.append({"root": root, "labels": dict(cnt)})
        rep = next(i for i in members if keep[i]["cls"] == cls)
        items.append({"group": root, "cls": cls, "path": keep[rep]["path"],
                      "file": keep[rep]["file"], "group_size": len(members)})
    print("mục sau khi gộp nhóm:", len(items), "| nhóm xung đột nhãn:", len(conflicts))

    # ---- 4. split theo nhóm, tầng lớp
    by_cls = defaultdict(list)
    for it in items:
        by_cls[it["cls"]].append(it)
    splits = {TRAIN: [], VAL: [], TEST: []}
    for cls in CLASSES:
        its = sorted(by_cls.get(cls, []), key=lambda x: (x["group_size"], x["file"]))
        rng.shuffle(its)
        m = len(its)
        n_tr = max(1, int(round(m * 0.70)))
        n_va = max(1, int(round(m * 0.15)))
        splits[TRAIN] += its[:n_tr]
        splits[VAL] += its[n_tr:n_tr + n_va]
        splits[TEST] += its[n_tr + n_va:]
    print({k: len(v) for k, v in splits.items()})

    # ---- 5. copy + splits.csv
    if imgdir.exists():
        shutil.rmtree(imgdir)
    items.sort(key=lambda it: (it["cls"], it["file"]))
    for idx, it in enumerate(items):
        it["out_name"] = f"{idx:04d}_{it['file']}"
    for split in (TRAIN, VAL, TEST):
        for it in splits[split]:
            dst_dir = imgdir / split / it["cls"]
            dst_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(it["path"], dst_dir / it["out_name"])

    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "splits.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["split", "class", "file", "orig_file",
                                          "group", "group_size"])
        w.writeheader()
        for split in (TRAIN, VAL, TEST):
            for it in splits[split]:
                w.writerow({"split": split, "class": it["cls"], "file": it["out_name"],
                            "orig_file": it["file"], "group": it["group"],
                            "group_size": it["group_size"]})

    # ---- 6. report
    lines = [
        "# Prepare Data Report - Kaggle Otoscopic Image Dataset\n",
        f"- Source: `{src_dir}` ({n_raw} images, {len(CLASSES)} classes, 500x500 RGB)",
        f"- **Dedupe chính xác (MD5):** {n_raw} -> {n} ảnh unique (bỏ {dup_exact} bản trùng byte)",
        f"- **Near-duplicate (MAD<{th} trên 64x64, union-find):** {len(multi)} nhóm, "
        f"{sum(len(v) for v in multi)} ảnh",
        f"- Nhóm gộp còn xung đột nhãn (đã gán theo đa số): {len(conflicts)}",
        f"- **Số mẫu sạch cuối:** {len(items)} (1 đại diện/nhóm)",
        f"- Split 70/15/15 tầng lớp **theo nhóm near-dup** (không leak): "
        f"{len(splits[TRAIN])}/{len(splits[VAL])}/{len(splits[TEST])}",
        f"- Seed: {SEED}\n",
        "| Split | " + " | ".join(CLASSES) + " | Tổng |",
        "|---|" + "---:|" * (len(CLASSES) + 1),
    ]
    for s in (TRAIN, VAL, TEST):
        c = Counter(it["cls"] for it in splits[s])
        lines.append(f"| {s} | " + " | ".join(str(c.get(k, 0)) for k in CLASSES)
                     + f" | {len(splits[s])} |")
    lines.append("\n## Nhóm near-dup lớn nhất (top 10)\n")
    lines += ["| group | size | labels |", "|---:|---:|---|"]
    for g in sorted(groups.values(), key=len, reverse=True)[:10]:
        lines.append(f"| {find(g[0])} | {len(g)} | "
                     f"{dict(Counter(keep[i]['cls'] for i in g))} |")
    lines += [
        "\n> Cảnh báo: gộp theo ảnh, không biết bệnh nhân. Ảnh cùng bệnh nhân nhưng khác góc "
        "chụp có thể vẫn nằm ở nhóm khác. Muốn chặt hơn: giảm --threshold về 4.0.",
    ]
    report.write_text("\n".join(lines), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
