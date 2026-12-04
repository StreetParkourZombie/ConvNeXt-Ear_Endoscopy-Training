# -*- coding: utf-8 -*-
"""Render detailed Mermaid architecture figures for models A-F.

Figures follow the detailed style used in README.md. Requires @mermaid-js/mermaid-cli
(`mmdc`) on PATH. Outputs PNG/SVG to logs/figures/.
"""
from __future__ import annotations

import json

import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "logs" / "figures"
MMD_DIR = OUT / "mmd"
OUT.mkdir(parents=True, exist_ok=True)
MMD_DIR.mkdir(parents=True, exist_ok=True)

INIT = "%%{init: {'theme':'base', 'themeVariables': {'fontSize':'15px', 'fontFamily':'Arial, sans-serif'}}}%%\n"

BACKBONE_V1 = '''    Img["Ảnh nội soi tai<br/>224×224×3"] --> Stem["Stem<br/>Conv 4×4, stride 4<br/>56×56 × 96"]
    subgraph Backbone["ConvNeXt-Tiny Backbone — V1 Block: DW7 → LN → PW1 → GELU → PW2 → LayerScale → +skip"]
        Stem --> S1["Stage 1<br/>3 blocks<br/>56×56 × 96"]
        S1 --> S2["Stage 2<br/>3 blocks<br/>28×28 × 192"]
        S2 --> S3["Stage 3<br/>9 blocks<br/>14×14 × 384"]
        S3 --> S4["Stage 4<br/>3 blocks<br/>7×7 × 768"]
    end
'''

BACKBONE_V2 = '''    Img["Ảnh nội soi tai<br/>224×224×3"] --> Stem["Stem V2<br/>Conv 4×4, stride 4<br/>LN channels_first<br/>56×56 × 96"]
    subgraph Backbone["ConvNeXt-V2-Tiny Backbone — V2 Block: DW7 → LN → PW1 → GELU → GRN → PW2 → +skip"]
        Stem --> S1["Stage 1<br/>3 V2 blocks<br/>56×56 × 96"]
        S1 --> S2["Stage 2<br/>3 V2 blocks<br/>28×28 × 192"]
        S2 --> S3["Stage 3<br/>9 V2 blocks<br/>14×14 × 384"]
        S3 --> S4["Stage 4<br/>3 V2 blocks<br/>7×7 × 768"]
    end
'''

STYLE = '''
    classDef blue fill:#4F81BD,stroke:#1A365D,color:#fff,stroke-width:1.5px;
    classDef teal fill:#17A2B8,stroke:#1A365D,color:#fff,stroke-width:1.5px;
    classDef green fill:#4F9D69,stroke:#1A365D,color:#fff,stroke-width:1.5px;
    classDef purple fill:#7C3AED,stroke:#1A365D,color:#fff,stroke-width:1.5px;
    classDef amber fill:#F59E0B,stroke:#1A365D,color:#fff,stroke-width:1.5px;
    classDef note fill:#FEF3C7,stroke:#B45309,color:#7C2D12,stroke-width:1.2px;
    class Img,Stem,S1,S2,S3,S4 blue;
'''

DIAGRAMS = {
    "architecture_a_baseline": INIT + '''flowchart LR
''' + BACKBONE_V1 + '''
    S4 --> GAP["Global Average Pooling<br/>7×7 → 1×1<br/>Vector 768D"]
    GAP --> Norm["LayerNorm / norm_pre<br/>768D"]
    Norm --> Drop["Dropout 0.2"]
    Drop --> Head["Linear 768 → 5"]
    Head --> Out["5 lớp bệnh lý"]
    Note["Chỉ dùng đặc trưng sâu cuối<br/>GAP sớm làm mất vị trí tổn thương nhỏ"] -.-> GAP
''' + STYLE + '''    class GAP,Norm,Drop teal;
    class Head,Out green;
    class Note note;
''',
    "architecture_b_concat": INIT + '''flowchart LR
''' + BACKBONE_V1 + '''
    S2 -->|"GAP → LN → Linear 192→128"| P2["v2<br/>128D"]
    S3 -->|"GAP → LN → Linear 384→128"| P3["v3<br/>128D"]
    S4 -->|"GAP → LN → Linear 768→128"| P4["v4<br/>128D"]
    P2 --> Concat["Concat<br/>384D"]
    P3 --> Concat
    P4 --> Concat
    Concat --> Drop["Dropout 0.2"]
    Drop --> Head["Linear 384 → 5"]
    Head --> Out["5 lớp bệnh lý"]
    Note["Vẫn nén không gian bằng GAP<br/>nên mất bản đồ vị trí chi tiết"] -.-> Concat
''' + STYLE + '''    class P2,P3,P4 teal;
    class Concat purple;
    class Head,Out green;
    class Note note;
''',
    "architecture_c_weighted": INIT + '''flowchart LR
''' + BACKBONE_V1 + '''
    S2 -->|"GAP → LN → Linear 192→128"| P2["v2<br/>128D"]
    S3 -->|"GAP → LN → Linear 384→128"| P3["v3<br/>128D"]
    S4 -->|"GAP → LN → Linear 768→128"| P4["v4<br/>128D"]
    P2 --> W["Trọng số học được<br/>w = Softmax(w2,w3,w4)"]
    P3 --> W
    P4 --> W
    W --> Sum["Tổng có trọng số<br/>Σ wi·vi<br/>128D"]
    Sum --> Drop["Dropout 0.2"]
    Drop --> Head["Linear 128 → 5"]
    Head --> Out["5 lớp bệnh lý"]
    Note["Trọng số thường gần đều<br/>các tầng đóng góp tương đương"] -.-> W
''' + STYLE + '''    class P2,P3,P4 teal;
    class W,Sum purple;
    class Head,Out green;
    class Note note;
''',
    "architecture_d_sga": INIT + '''flowchart LR
''' + BACKBONE_V1 + '''
    S3 -->|"Conv 1×1 + BN<br/>giữ 14×14 = 196 vị trí"| KV["Keys / Values<br/>196 × 128"]
    S4 -->|"GAP + LN + Linear 768→128"| Q["Query<br/>1 × 128"]
    Q --> Cross["Spatial Cross-Attention<br/>Attended = Softmax(Q·K^T/sqrt(d))·V"]
    KV --> Cross
    Cross --> Attn["Attended vector<br/>128D"]
    Q --> Gate((+))
    Attn -->|"σ(gate)"| Gate
    Gate --> Fused["Q + σ(gate)·Attended<br/>128D"]
    Fused --> LN["LayerNorm → Dropout 0.2"]
    LN --> Head["Linear 128 → 5"]
    Head --> Out["5 lớp bệnh lý"]
    Note["Stage 3 giữ bản đồ không gian<br/>giúp chọn vùng tổn thương nhỏ"] -.-> KV
''' + STYLE + '''    class KV,Q teal;
    class Cross,Attn purple;
    class Gate amber;
    class Fused,LN,Head,Out green;
    class Note note;
''',
    "architecture_e_v2_baseline": INIT + '''flowchart LR
''' + BACKBONE_V2 + '''
    S4 --> Norm["norm_pre / LayerNorm<br/>768D"]
    Norm --> GAP["Global Average Pooling<br/>7×7 → 1×1<br/>Vector 768D"]
    GAP --> Drop["Dropout 0.2"]
    Drop --> Head["Linear 768 → 5"]
    Head --> Out["5 lớp bệnh lý"]
    GRN["GRN — Global Response Normalization<br/>Gx = L2 norm mỗi kênh<br/>Nx = Gx / mean(Gx)<br/>y = gamma·(x·Nx) + beta + x"] -.-> S2
    Scratch["From scratch<br/>pretrained=False"] -.-> Stem
''' + STYLE + '''    class GAP,Norm,Drop teal;
    class Head,Out green;
    class GRN,Scratch note;
''',
    "architecture_f_v2_msf": INIT + '''flowchart LR
''' + BACKBONE_V2 + '''
    S2 -->|"GAP → LN → Linear 192→128"| F2["f2<br/>128D<br/>chi tiết nông"]
    S3 -->|"Conv 1×1 + BN<br/>giữ 196 vị trí"| KV["K,V<br/>196 × 128"]
    S4 -->|"GAP → LN → Linear 768→128"| Q["Q<br/>1 × 128"]
    S4 -->|"GAP → LN → Linear 768→128"| F4["f4<br/>128D<br/>ngữ nghĩa sâu"]
    Q --> Cross["Spatial Cross-Attention<br/>Attended = Softmax(Q·K^T/sqrt(d))·V"]
    KV --> Cross
    Cross --> Attn["Attended<br/>128D"]
    Q --> Gate((+))
    Attn -->|"σ(gate)"| Gate
    Gate --> U["u = Q + σ(gate)·Attended<br/>128D"]
    F2 --> M["m = LayerNorm(f2 + f4)<br/>128D"]
    F4 --> M
    U --> Z["z = LayerNorm(u + alpha·m)<br/>alpha học được"]
    M --> Z
    Z --> LN["LayerNorm → Dropout 0.2"]
    LN --> Head["Linear 128 → 5"]
    Head --> Out["5 lớp bệnh lý"]
    Scratch["From scratch<br/>pretrained=False"] -.-> Stem
    Reason["f2 giữ vết nhỏ<br/>f4 giữ ngữ nghĩa<br/>K/V chọn vùng chú ý"] -.-> M
''' + STYLE + '''    class F2,F4,KV,Q teal;
    class Cross,Attn,M,Z purple;
    class Gate amber;
    class U,LN,Head,Out green;
    class Scratch,Reason note;
''',
}


def main():
    mmdc = shutil.which("mmdc") or shutil.which("mmdc.cmd")
    if not mmdc:
        raise SystemExit("mmdc not found on PATH")

    chrome = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    puppeteer_cfg = []
    if chrome.exists():
        cfg = MMD_DIR / "puppeteer.json"
        cfg.write_text(json.dumps({"executablePath": str(chrome)}), encoding="utf-8")
        puppeteer_cfg = ["-p", str(cfg)]

    for name, source in DIAGRAMS.items():
        mmd = MMD_DIR / f"{name}.mmd"
        mmd.write_text(source, encoding="utf-8")
        for ext in ("png", "svg"):
            out = OUT / f"{name}.{ext}"
            cmd = [mmdc, "-i", str(mmd), "-o", str(out), "-b", "white", "-s", "2", *puppeteer_cfg]
            subprocess.run(cmd, check=True, cwd=ROOT)
            print("Saved:", out)
    print("Done detailed Mermaid figures.")


if __name__ == "__main__":
    main()
