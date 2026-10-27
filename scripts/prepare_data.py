"""Chuẩn bị dataset Ear Imagery (Figshare) cho Đề tài 6: dedupe + split không leak.

Chạy: python scripts/prepare_data.py
Xuất: data/processed/{images,train,val,test} + data/processed/splits.csv + data/processed/prepare_report.md
"""
from __future__ import annotations

import csv
import hashlib
import os
import random
import shutil
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "datasets" / "FigShare" / "data" / "Datos"
OUT = ROOT / "data" / "processed"
IMGDIR = OUT / "images"
REPORT = OUT / "prepare_report.md"

TRAIN, VAL, TEST = "train", "val", "test"
SEED = 42
NEAR_THRESHOLD = 6.0  # mean abs diff trên thumbnail 64x64


def dhash64(p: Path) -> np.ndarray:
    im = Image.open(p).convert("L").resize((64, 64), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32)


def md5(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def main() -> None:
    random.seed(SEED)
    rng = np.random.default_rng(SEED)

    # ---- thu thập + index md5
    rows = []
    by_md5: dict[str, list[int]] = defaultdict(list)
    for split in sorted(os.listdir(SRC)):
        for cls in sorted(os.listdir(SRC / split)):
            for f in sorted(os.listdir(SRC / split / cls)):
                p = SRC / split / cls / f
                rec = {"src_split": split, "cls": cls, "file": f, "path": p}
                rows.append(rec)
                by_md5[md5(p)].append(len(rows) - 1)

    # ---- dedupe chính xác: giữ ảnh từ Training-validation (tránh mất dữ liệu train),
    #      ảnh test trùng -> đưa về cùng 1 ảnh vật lý (ảnh trùng chỉ tồn tại 1 lần)
    keep_md5: set[str] = set()
    keep_idx = []
    for idx, rec in enumerate(rows):
        if rec["src_split"] == "Testing":
            continue  # xử lý sau qua md5 trùng
    # ưu tiên giữ bản từ Training-validation
    for md5v, idxs in by_md5.items():
        cands = [i for i in idxs if rows[i]["src_split"] == "Training-validation"]
        if cands:
            keep_idx.append(cands[0])
            keep_md5.add(md5v)
        else:
            keep_idx.append(idxs[0])
            keep_md5.add(md5v)
    # test-only ảnh (không trùng train-val) cũng giữ
    for idx, rec in enumerate(rows):
        if rec["src_split"] == "Testing" and rec["path"] is not None:
            m = md5(rec["path"])
            if m not in keep_md5:
                keep_idx.append(idx)
                keep_md5.add(m)
    keep = [rows[i] for i in sorted(set(keep_idx))]
    print("sau dedupe chính xác:", len(keep))

    # ---- near-duplicate clustering trên ảnh unique (MAD thumbnail 64x64)
    feats = [dhash64(r["path"]) for r in keep]
    n = len(keep)
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    # ưu tiên dùng các ảnh training-validation làm đại diện nhóm
    order = sorted(range(n), key=lambda i: 0 if keep[i]["src_split"] == "Training-validation" else 1)
    for i in range(n):
        for j in range(i + 1, n):
            a, b = order[i], order[j]
            if find(a) == find(b):
                continue
            d = float(np.abs(feats[a] - feats[b]).mean())
            if d < NEAR_THRESHOLD:
                union(a, b)

    groups: dict[int, list[int]] = defaultdict(list)
    for i in range(n):
        groups[find(i)].append(i)
    multi = [v for v in groups.values() if len(v) > 1]
    print("nhóm near-dup (>=2):", len(multi), "ảnh trong nhóm:", sum(len(v) for v in multi))
    conflicts = [v for v in multi if len({keep[i]["cls"] for i in v}) > 1]
    print("nhóm có xung đột nhãn:", len(conflicts))
    if conflicts:
        for v in conflicts[:5]:
            print("  CONFLICT:", [(keep[i]["cls"], keep[i]["file"]) for i in v])

    # ---- gán nhãn ổn định cho từng ảnh duy nhất
    # group representative: lấy ảnh Training-validation nếu có (giữ nguyên dữ liệu gốc), else ảnh bất kỳ
    rep_of_group = {}
    for v in groups.values():
        rep = min(v, key=lambda i: 0 if keep[i]["src_split"] == "Training-validation" else 1)
        for i in v:
            rep_of_group[i] = rep

    # mỗi group -> một mục; tên file = representative
    items = []
    for root, members in groups.items():
        rep = rep_of_group[root]
        items.append({"group": root, "cls": keep[rep]["cls"], "path": keep[rep]["path"],
                      "file": keep[rep]["file"]})
    print("tổng mục duy nhất:", len(items))

    # ---- split theo group: train 70 / val 15 / test 15 (tầng lớp, theo nhóm)
    by_cls = defaultdict(list)
    for it in items:
        by_cls[it["cls"]].append(it)
    splits = {TRAIN: [], VAL: [], TEST: []}
    for cls, its in by_cls.items():
        rng.shuffle(its)
        n_tr = max(1, int(round(len(its) * 0.70)))
        n_va = max(1, int(round(len(its) * 0.15)))
        splits[TRAIN] += its[:n_tr]
        splits[VAL] += its[n_tr:n_tr + n_va]
        splits[TEST] += its[n_tr + n_va:]
    print({k: len(v) for k, v in splits.items()})

    # ---- copy ảnh theo cấu trúc ImageFolder (split/class/) + ghi splits.csv
    if IMGDIR.exists():
        shutil.rmtree(IMGDIR)
    # tên file ổn định, tránh trùng: <idx>_<tên gốc> (idx = thứ tự trong items đã sort)
    items.sort(key=lambda it: (it["cls"], it["file"], it["path"].parent.parent.name))
    for idx, it in enumerate(items):
        it["file"] = f"{idx:03d}_{it['file']}"
    for split in (TRAIN, VAL, TEST):
        for it in splits[split]:
            (IMGDIR / split / it["cls"]).mkdir(parents=True, exist_ok=True)
    csv_rows = []
    name_counter = {}
    for split in (TRAIN, VAL, TEST):
        for it in splits[split]:
            dst = IMGDIR / split / it["cls"] / it["file"]
            assert not dst.exists(), f"trùng tên file: {dst}"
            shutil.copy2(it["path"], dst)
            key = (split, it["cls"], it["file"])
            name_counter[key] = name_counter.get(key, 0) + 1
            csv_rows.append({"split": split, "class": it["cls"], "file": it["file"],
                             "src_split": "trainval" if it["path"].parent.parent.name == "Training-validation" else "test",
                             "group": it["group"]})
    with open(OUT / "splits.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["split", "class", "file", "src_split", "group"])
        w.writeheader()
        w.writerows(csv_rows)

    # ---- report
    lines = [
        "# Prepare Data Report — Ear Imagery Database (Figshare)\n",
        f"- Đầu vào: `{SRC}` (880 file, 4 lớp)",
        f"- **Dedupe chính xác (MD5):** 880 → {n} ảnh unique",
        f"- **Near-duplicate (MAD<{NEAR_THRESHOLD} trên 64x64):** {len(multi)} nhóm, {sum(len(v) for v in multi)} ảnh",
        f"- Xung đột nhãn trong nhóm near-dup: {len(conflicts)}",
        f"- **Số mẫu sạch cuối:** {len(items)} (1 đại diện / nhóm)",
        f"- Split theo **nhóm near-dup** (không leak giữa train/val/test): 70/15/15 tầng lớp",
        f"- Seed: {SEED}\n",
        "| Split | Chronic otitis media | Earwax plug | Myringosclerosis | Normal | Tổng |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for s in (TRAIN, VAL, TEST):
        c = Counter(it["cls"] for it in splits[s])
        lines.append(f"| {s} | {c.get('Chronic otitis media', 0)} | {c.get('Earwax plug', 0)} | "
                     f"{c.get('Myringosclerosis', 0)} | {c.get('Normal', 0)} | {len(splits[s])} |")
    lines += [
        "\n- Tổng train/val/test (tỷ lệ):",
        f"  - {len(splits[TRAIN])} / {len(splits[VAL])} / {len(splits[TEST])} "
        f"({len(splits[TRAIN])/len(items):.1%} / {len(splits[VAL])/len(items):.1%} / {len(splits[TEST])/len(items):.1%})",
        "\n> ⚠️ Vẫn còn nguy cơ: ảnh cùng bệnh nhân/video khác nhau trong cùng nhóm MAD<6 "
        "(cluster theo ảnh không biết bệnh nhân). Nếu cần chặt hơn, nâng threshold hoặc kiểm thủ công.",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(REPORT)


if __name__ == "__main__":
    main()
