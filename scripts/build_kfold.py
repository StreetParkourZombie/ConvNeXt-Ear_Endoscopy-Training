"""Build 5-fold Stratified Group K-Fold (group = 6-dihedral cluster, THR 6.0).

Output: data/folds/fold{1..5}/{train,val,test}/<class>/<file>  (hardlinks)
Also writes data/folds/folds.csv and data/folds/clusters.csv.
"""
from __future__ import annotations

import csv
import json
import os
import random
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(r"d:\Master Exers\Deep Learning")
CANDIDATE_DIRS = [
    ROOT / "data" / "processed_kaggle" / "images",
    ROOT / "datasets" / "Kaggle" / "Otoscopic Image Dataset",
    ROOT / "data" / "raw_kaggle" / "images",
    ROOT / "data" / "raw_kaggle" / "Otoscopic Image Dataset",
]
IMG = next((p for p in CANDIDATE_DIRS if p.is_dir()), None)
OUT = ROOT / "data" / "folds"
CACHE = ROOT / "data" / "folds_clusters.npy"
S = 64
THR = 6.0
KFOLD = 5
SEED = 42
VAL_FRAC = 0.15          # inner val, carved from the non-test clusters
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


def load(p):
    with Image.open(p) as im:
        return np.asarray(im.convert("L").resize((S, S), Image.BILINEAR),
                          dtype=np.float32).ravel()


def cluster_all(paths):
    X = np.stack([load(p) for p in paths])
    n = len(paths)
    VAR = {k: np.stack([f(x) for x in X]) for k, f in TFv.items()}
    VN = {k: (v * v).sum(1) for k, v in VAR.items()}
    par = list(range(n))

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for i in range(0, n, 64):
        A = X[i:i + 64]
        an = (A * A).sum(1)
        b = np.full((len(A), n), np.inf)
        for k, v in VAR.items():
            d2 = an[:, None] + VN[k][None, :] - 2.0 * (A @ v.T)
            b = np.minimum(b, np.sqrt(np.maximum(d2, 0.0)) / S)
        for r in range(len(A)):
            gi = i + r
            for h in np.where(b[r, gi + 1:] < THR)[0]:
                gj = gi + 1 + h
                ra, rb = find(gi), find(gj)
                if ra != rb:
                    par[rb] = ra
    lab = np.array([find(i) for i in range(n)])
    _, inv = np.unique(lab, return_inverse=True)
    return inv


def get_clusters(paths):
    if CACHE.exists():
        lab = np.load(CACHE)
        if len(lab) == len(paths):
            print(f"[cache] clusters from {CACHE}")
            return lab
    print("[cluster] computing 6-dihedral Union-Find over all images (slow)...")
    lab = cluster_all(paths)
    np.save(CACHE, lab)
    print(f"[cache] saved {CACHE}")
    return lab


def main():
    assert IMG is not None, f"Không tìm thấy thư mục dataset. Đã thử: {[str(p) for p in CANDIDATE_DIRS]}"
    print(f"[input] Dùng dataset nguồn tại: {IMG}")
    paths, classes = [], []
    # Nếu là thư mục đã chia split (train/val/test)
    if any((IMG / sp).is_dir() for sp in ("train", "val", "test")):
        for sp in ("train", "val", "test"):
            sp_dir = IMG / sp
            if sp_dir.is_dir():
                for p in sorted(sp_dir.rglob("*.jpg")):
                    paths.append(p)
                    classes.append(p.parent.name)
    else:
        # Nếu là thư mục thô dạng <root>/<class>/<file>.jpg
        for c in CLASSES:
            c_dir = IMG / c
            if c_dir.is_dir():
                for p in sorted(c_dir.glob("*.*")):
                    if p.suffix.lower() in [".jpg", ".jpeg", ".png"]:
                        paths.append(p)
                        classes.append(c)
    classes = np.array(classes)
    assert len(paths) > 0, f"Không tìm thấy ảnh nào trong {IMG}"
    lab = get_clusters(paths)
    ncl = int(lab.max() + 1)
    print(f"[all] {len(paths)} files -> {ncl} clusters ({len(paths)/ncl:.2f}x)")

    cl_cls, cl_members = {}, defaultdict(list)
    for i, c in enumerate(lab):
        cl_cls[int(c)] = classes[i]
        cl_members[int(c)].append(i)
    sizes = defaultdict(int)
    for c in cl_members:
        sizes[len(cl_members[c])] += 1
    print("[all] cluster size histogram:", dict(sorted(sizes.items())))

    # ---- stratified group k-fold: assign whole clusters, balance per class ----
    rng = random.Random(SEED)
    fold_of_cluster = {}
    for cls in CLASSES:
        cl = sorted(c for c in cl_members if cl_cls[c] == cls)
        rng.shuffle(cl)
        for j, c in enumerate(cl):
            fold_of_cluster[c] = j % KFOLD
        cnt = defaultdict(int)
        for c in cl:
            cnt[fold_of_cluster[c]] += 1
        print(f"  {cls:22s} {len(cl):3d} clusters -> folds "
              + " ".join(f"f{k}:{cnt[k]:2d}" for k in range(KFOLD)))

    # ---- inner val: 15% of clusters, per class, out of the non-test pool ----
    rows = []
    for k in range(KFOLD):
        test_c = {c for c, f in fold_of_cluster.items() if f == k}
        pool = [c for c in fold_of_cluster if fold_of_cluster[c] != k]
        val_c = set()
        for cls in CLASSES:
            cand = sorted(c for c in pool if cl_cls[c] == cls and c not in test_c)
            rng2 = random.Random(SEED * 1000 + k * 100 + CLASSES.index(cls))
            rng2.shuffle(cand)
            nv = max(1, int(round(VAL_FRAC * (len(cand) + len(
                [c for c in test_c if cl_cls[c] == cls])))))
            nv = min(nv, len(cand) - 1)
            val_c |= set(cand[:nv])
        tr_c = set(pool) - val_c
        for i, c in enumerate(lab):
            c = int(c)
            sp = "test" if c in test_c else ("val" if c in val_c else "train")
            rows.append({"fold": k + 1, "split": sp, "cluster": c,
                         "cls": classes[i], "path": str(paths[i]),
                         "fname": paths[i].name})
        n_files = defaultdict(int)
        for i, c in enumerate(lab):
            c = int(c)
            sp = "test" if c in test_c else ("val" if c in val_c else "train")
            n_files[sp] += 1
        per_cls = defaultdict(lambda: defaultdict(int))
        for c in test_c:
            per_cls["test"][cl_cls[c]] += 1
        for c in val_c:
            per_cls["val"][cl_cls[c]] += 1
        for c in tr_c:
            per_cls["train"][cl_cls[c]] += 1
        print(f"[fold {k+1}] clusters tr/va/te = {len(tr_c)}/{len(val_c)}/{len(test_c)}"
              f" | files {n_files['train']}/{n_files['val']}/{n_files['test']}")
        for sp in ("train", "val", "test"):
            print(f"    {sp:5s} " + " ".join(
                f"{cls[:10]}:{per_cls[sp][cls]}" for cls in CLASSES))

    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "folds.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["fold", "split", "cluster", "cls", "path", "fname"])
        w.writeheader()
        w.writerows(rows)

    # ---- materialize hardlink trees ----
    made = 0
    for r in rows:
        d = OUT / f"fold{r['fold']}" / r["split"] / r["cls"]
        d.mkdir(parents=True, exist_ok=True)
        dst = d / r["fname"]
        if dst.exists():
            continue
        try:
            os.link(r["path"], dst)
        except OSError:
            import shutil
            shutil.copy2(r["path"], dst)
        made += 1
    print(f"[link] {made} hardlinks created under {OUT}")

    meta = {"n_files": len(paths), "n_clusters": ncl, "kfold": KFOLD,
            "seed": SEED, "val_frac": VAL_FRAC, "thr": THR, "img": S,
            "cluster_sizes": dict(sorted(sizes.items()))}
    (OUT / "folds_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print("[done]", OUT / "folds_meta.json")


if __name__ == "__main__":
    main()

