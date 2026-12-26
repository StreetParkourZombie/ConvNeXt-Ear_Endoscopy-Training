# Các hình vẽ minh họa cho Câu 3

## Danh sách 7 hình vẽ

### [Hình 1: Kiến trúc tổng quan Model D (SGA-Fusion)](file:///d:/Master%20Exers/Deep%20Learning/docs/Research/Instructors/diagrams/hinh1_model_d_overview.html)
**Mô tả:** Kiến trúc tổng quan với màu phân biệt rõ ràng:
- Màu xám: Phần giống baseline (Stem, Stage 1-2, Classifier)
- Màu xanh + khoanh chữ nhật đỏ: Module cải tiến spatial (Stage 3, Stage 4)
- Màu cam + khoanh chữ nhật đỏ: Module cải tiến attention/fusion (Cross-Attention, Gated Fusion)

### [Hình 2: Nhánh không gian - Stage 3 Spatial Branch](file:///d:/Master%20Exers/Deep%20Learning/docs/Research/Instructors/diagrams/hinh2_stage3_spatial.html)
**Mô tả:** Chiếu 1×1 giữ nguyên spatial 14×14
- Input: 14×14×384
- Conv 1×1 → 14×14×128
- Flatten → 196 tokens (Keys/Values)

### [Hình 3: Nhánh ngữ cảnh - Stage 4 Context Branch](file:///d:/Master%20Exers/Deep%20Learning/docs/Research/Instructors/diagrams/hinh3_stage4_context.html)
**Mô tả:** Nén spatial thành semantic context
- Input: 7×7×768
- GAP → 1×1×768
- LayerNorm + Linear 768→128
- Output: 1 token (Query)

### [Hình 4: Cross-Attention Mechanism (4 heads)](file:///d:/Master%20Exers/Deep%20Learning/docs/Research/Instructors/diagrams/hinh4_cross_attention.html)
**Mô tả:** Query hỏi 196 vị trí spatial
- Multi-head attention với 4 heads
- Attention scores: QK^T / √32
- Softmax → weights → Weighted sum
- Concat 4 heads → Output projection

### [Hình 5: Attention Map Visualization 14×14](file:///d:/Master%20Exers/Deep%20Learning/docs/Research/Instructors/diagrams/hinh5_attention_map.html)
**Mô tả:** Heatmap 14×14 trực quan hóa vùng chú ý
- Reshape [B,196] → [B,14,14]
- Heatmap overlay với màu (xanh→vàng→đỏ)
- **Có disclaimer:** Công cụ trực quan hóa, không phải bằng chứng định vị

### [Hình 6: Gated Residual Fusion](file:///d:/Master%20Exers/Deep%20Learning/docs/Research/Instructors/diagrams/hinh6_gated_fusion.html)
**Mô tả:** Gate tự học tỷ lệ context vs spatial
- Query + sigmoid(g) × Attended
- Gate g init=0 (ban đầu cân bằng)
- Residual connection + gated term

### [Hình 7: So sánh Model A (baseline) vs Model D](file:///d:/Master%20Exers/Deep%20Learning/docs/Research/Instructors/diagrams/hinh7_comparison_a_vs_d.html)
**Mô tả:** Pipeline side-by-side
- Model A: Stage 3→GAP, Stage 4→GAP (mất spatial)
- Model D: Stage 3 giữ 14×14, Cross-Attention (giữ spatial)
- Highlight điểm khác biệt chính

## Cách sử dụng

1. Mở từng file HTML trong trình duyệt để xem diagram
2. Copy diagram vào file Word bằng cách screenshot hoặc export PNG
3. Các diagram có style nhất quán với màu phân biệt rõ ràng theo yêu cầu

## Lưu ý kỹ thuật

- Tất cả diagrams dùng SVG inline - render sắc nét
- Màu xám: Baseline (giống Model A)
- Màu xanh/cam + chữ nhật đỏ: Module cải tiến
- Font chữ: Segoe UI (Windows default) - đẹp và rõ ràng
- Hình 5 có disclaimer đầy đủ về attention map visualization

