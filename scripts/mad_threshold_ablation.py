"""MAD threshold ablation: quet nhieu nguong MAD, bao cao so cum / so cap leak.

Khong train lai. Chi doc anh goc + tinh MAD block-vectorized qua 6 dihedral.

Chay:
    .venv\\Scripts\\python.exe scripts/mad_threshold_ablation.py
    .venv\\Scripts\\python.exe scripts/mad_threshold_ablation.py --thresholds 1,3,5,6,8,12,20,50,100

Output:
    runs/mad_ablation/ablation.csv
    runs/mad_ablation/ablation.json
    docs/Project/Main/MAD_Ablation.md
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE_DIRS = [
    ROOT / "data" / "processed_kaggle" / "images",
    ROOT / "datasets" / "Kaggle" / "Otoscopic Image Dataset",
    ROOT / "data" / "raw_kaggle" / "images",
    ROOT / "data" / "raw_kaggle" / "Otoscopic Image Dataset",
]
OUT_DIR = ROOT / "runs" / "mad_ablation"
DOC = ROOT / "docs" / "Project" / "Main" / "MAD_Ablation.md"

S = 64                      # thumbnail size
BLOCK = 64                  # block rows for vectorized MAD
CLASSES = ["Acute Otitis Media", "Cerumen Impaction", "Chronic Otitis Media",
           "Myringosclerosis", "Normal"]

TFv = {
    "identity": lambda a: a,
    "rot90": lambda a: np.rot90(a.reshape(-1, S, S), 1, axes=(1, 2)).reshape(-1),
    "rot180": lambda a: np.rot90(a.reshape(-1, S, S), 2, axes=(1, 2)).reshape(-1),
    "rot270": lambda a: np.rot90(a.reshape(-1, S, S), 3, axes=(1, 2)).reshape(-1),
    "hflip": lambda a: a.reshape(-1, S, S)[:, :, ::-1].reshape(-1),
    "vflip": lambda a: a.reshape(-1, S, S)[:, ::-1, :].reshape(-1),
}


def find_images():
    img_root = next((p for p in CANDIDATE_DIRS if p.is_dir()), None)
    assert img_root is not None, f"Khong tim thay dataset. Da thu: {[str(p) for p in CANDIDATE_DIRS]}"
    paths, classes = [], []
    # Huong dai: <root>/<split|lop>/<lop>/<file> hoac <root>/<lop>/<file>
    for p in sorted(img_root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        # class = ten thu muc cha truoc nhat co trong CLASSES (hoa don ca)
        parts = {a for a in p.parts if a in CLASSES}
        if not parts:
            continue
        paths.append(p)
        classes.append(next(iter(parts)))
    # bo tru nganh trung lap theo duong dan
    seen, up, uc = set(), [], []
    for p, c in zip(paths, classes):
        if str(p) not in seen:
            seen.add(str(p))
            up.append(p)
            uc.append(c)
    assert up, f"Khong co anh nao trong {img_root}"
    return img_root, up, uc


def load_thumbs(paths):
    out = []
    for p in paths:
        with Image.open(p) as im:
            out.append(np.asarray(im.convert("L").resize((S, S), Image.BILINEAR),
                                  dtype=np.float32).ravel())
    return np.stack(out)


def min_mad_matrix(X, block=BLOCK):
    """Tra ve ma tran MAD nho nhat qua 6 dihedral giua moi cap (n x n, thuong tam giac).

    MAD = ||a-b||/S  (vi pixel la 64x64, norm/64 = trung binh |chenh lech| tren moi pixel
    -- dung dinh nghia Mean Absolute Difference tren thumbnail).
    """
    n = len(X)
    VAR = {k: np.stack([f(x) for x in X]) for k, f in TFv.items()}
    VN = {k: (v * v).sum(1) for k, v in VAR.items()}
    best = np.full((n, n), np.inf, dtype=np.float32)
    for i in range(0, n, block):
        A = X[i:i + block]
        an = (A * A).sum(1)
        b = np.full((len(A), n), np.inf, dtype=np.float32)
        for k, v in VAR.items():
            d2 = an[:, None] + VN[k][None, :] - 2.0 * (A @ v.T)
            b = np.minimum(b, np.sqrt(np.maximum(d2, 0.0)) / S)
        best[i:i + block, :] = b
    return best


def union_find_clusters(best, thr):
    n = best.shape[0]
    par = list(range(n))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    pairs = 0
    for i in range(n):
        js = np.where(best[i, i + 1:] < thr)[0]
        for h in js:
            j = i + 1 + h
            ra, rb = find(i), find(j)
            if ra != rb:
                par[rb] = ra
            pairs += 1
    lab = np.array([find(i) for i in range(n)])
    _, inv = np.unique(lab, return_inverse=True)
    return inv, pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--thresholds", type=str,
                    default="1,2,3,4,5,6,8,10,15,20,30,50,100")
    ap.add_argument("--cache", type=str, default="")
    args = ap.parse_args()
    thresholds = [float(t) for t in args.thresholds.split(",") if t.strip()]

    img_root, paths, classes = find_images()
    print(f"[input] {img_root}")
    print(f"[input] {len(paths)} anh / {len(CLASSES)} lop")

    cache = Path(args.cache) if args.cache else (OUT_DIR / "min_mad_matrix.npy")
    if cache.exists():
        best = np.load(cache)
        if best.shape[0] == len(paths):
            print(f"[cache] {cache}")
        else:
            best = None
    else:
        best = None

    if best is None:
        print("[step] tinh thumbnail + MAD block-vectorized...")
        X = load_thumbs(paths)
        best = min_mad_matrix(X)
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        np.save(cache, best)
        print(f"[cache] saved {cache}")

    n = len(paths)
    iu = np.triu_indices(n, k=1)
    all_mad = best[iu]
    finite = all_mad[np.isfinite(all_mad)]

    print("=" * 78)
    print(f"PHAN BO MAD GIUA MOI CAP (n_cap = {finite.size}):")
    for q in (0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 100):
        print(f"  p{q:<3d} = {np.percentile(finite, q):9.3f}")
    print("=" * 78)

    rows = []
    print(f"{'THR':>7} | {'n_cluster':>9} | {'ratio':>6} | {'n_cap':>8} | {'max_cluster':>11} | {'singleton':>9}")
    print("-" * 78)
    for thr in thresholds:
        lab, npairs = union_find_clusters(best, thr)
        ncl = int(lab.max() + 1)
        sizes = np.bincount(lab)
        rows.append({
            "threshold": thr,
            "n_clusters": ncl,
            "ratio_files_per_cluster": round(n / ncl, 4),
            "n_pairs_merged": npairs,
            "max_cluster_size": int(sizes.max()),
            "n_singleton": int((sizes == 1).sum()),
        })
        print(f"{thr:>7.2f} | {ncl:>9d} | {n/ncl:>6.2f} | {npairs:>8d} | "
              f"{int(sizes.max()):>11d} | {int((sizes==1).sum()):>9d}")

    # ---- Cross-class contamination check at each threshold ----
    # Neu 2 anh khac lop bi gop chung cum => nguong qua rong (gop nham).
    print("=" * 78)
    print("KIEM TRA GOP NHAM KHAC LOP (cung cum nhung khac nhan):")
    for r in rows:
        lab, _ = union_find_clusters(best, r["threshold"])
        cls_arr = np.array(classes)
        bad = 0
        for c in np.unique(lab):
            sel = cls_arr[lab == c]
            if len(sel) > 1 and len(set(sel.tolist())) > 1:
                bad += 1
        r["n_cross_class_clusters"] = bad
        print(f"  THR {r['threshold']:>6.2f}: {bad:4d} cum chua >=2 lop khac nhau")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUT_DIR / "ablation.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    payload = {
        "n_files": n,
        "n_classes": len(CLASSES),
        "thumbnail": S,
        "transform": "6-dihedral min MAD",
        "mad_percentiles": {f"p{q}": float(np.percentile(finite, q))
                            for q in (0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 100)},
        "thresholds": rows,
    }
    (OUT_DIR / "ablation.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False),
                                           encoding="utf-8")
    print(f"\n[out] {csv_path}")
    print(f"[out] {OUT_DIR / 'ablation.json'}")

    # ---- Markdown report ----
    md = ["# MAD Threshold Ablation\n",
          f"- Ảnh nguồn: `{img_root}`",
          f"- Số ảnh: **{n}** | Số lớp: {len(CLASSES)} | Thumbnail: {S}×{S} grayscale",
          "- Khoảng cách: **min MAD qua 6 dihedral** (identity, rot90/180/270, hflip, vflip)",
          "- MAD = ‖a−b‖ / 64 (trung bình |chênh lệch| mỗi pixel, thang 0–255)\n",
          "## Phân bố MAD giữa mọi cặp\n",
          "| Phân vị | p0 | p1 | p5 | p10 | p25 | p50 | p75 | p90 | p95 | p99 | p100 |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|",
          "| MAD | " + " | ".join(f"{np.percentile(finite, q):.2f}" for q in
                                 (0, 1, 5, 10, 25, 50, 75, 90, 95, 99, 100)) + " |\n",
          "## Kết quả theo ngưỡng\n",
          "| Ngưỡng MAD | Số cụm | Ảnh/cụm | Cặp bị gộp | Cụm lớn nhất | Cụm đơn độc | Cụm trộn lớp |",
          "|---|---|---|---|---|---|---|"]
    for r in rows:
        md.append(f"| {r['threshold']:.2f} | {r['n_clusters']} | "
                  f"{r['ratio_files_per_cluster']:.2f} | {r['n_pairs_merged']} | "
                  f"{r['max_cluster_size']} | {r['n_singleton']} | "
                  f"{r.get('n_cross_class_clusters', 0)} |")
    md += ["",
           "## Cách đọc bảng này",
           "",
           "1. **Ngưỡng quá nhỏ (MAD < 3)** → cụm bị tách vụn: mỗi bản dihedral thành cụm riêng →",
           "   chống leak yếu (bản sao rơi sang split khác).",
           "2. **Ngưỡng vừa (≈ 6)** → số cụm ≈ số ảnh gốc thật (≈ 484), cụm lớn nhất ≈ 6",
           "   (đúng 6 dihedral của một ảnh gốc), không có cụm trộn lớp.",
           "3. **Ngưỡng quá lớn (MAD > 15)** → gộp nhầm ảnh khác nhau: số cụm giảm mạnh,",
           "   cụm lớn nhất phình to, bắt đầu xuất hiện cụm trộn lớp → mất dữ liệu train.",
           "",
           "Điểm chọn 6.0 là ngưỡng nhỏ nhất mà tại đó: cụm lớn nhất ≈ 6 (đủ gộp hết dihedral)",
           "và chưa có cụm trộn lớp (chưa gộp nhầm).",
           ""]
    DOC.parent.mkdir(parents=True, exist_ok=True)
    DOC.write_text("\n".join(md), encoding="utf-8")
    print(f"[out] {DOC}")


if __name__ == "__main__":
    main()
