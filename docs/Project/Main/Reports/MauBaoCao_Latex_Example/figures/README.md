![1796360511784](image/README/1796360511784.png)

# Minh chứng 2.2.2 — đủ 4 ảnh thật

Yêu cầu gốc (`MauBaoCao_Latex_Base/chuong2.tex`, dòng 115): 4 ảnh màn hình
(1) thư viện ≥5 bài có metadata, (2) gắn thẻ chủ đề + xếp hạng, (3) chi tiết metadata
một bài (DOI/tóm tắt/nguồn/ấn phẩm), (4) xuất trích dẫn IEEE.

## Metadata đã bổ sung trong Zotero

Sửa trực tiếp `C:\Users\PC\Zotero\zotero.sqlite` sau khi đóng Zotero; backup tại
`%TMPDIR%/zotero_before_metadata_fix.sqlite`.

- item 8 `acm_3773078.3831818`: `Book Section` → `conferencePaper`; thêm DOI
  `10.1145/3773078.3831818`, `proceedingsTitle`, `series = RecSys '26`.
- Thẻ xếp hạng/chỉ mục: `SJR Q1` (6 bài), `CORE A` (4 bài),
  `CORE2020 B` + `CORE2023 A` (Harper), `Scopus/WoS` (6 bài), `DBLP/Scopus` (5 bài).
- Quick Copy: `bibliography=http://www.zotero.org/styles/ieee`.

## 4 ảnh trong thư mục này

| File                          | Nội dung minh chứng                                                                                                                                                                                                                                                                                                                                      |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `zotero_library_tags.png`   | Zotero `My Library`, 11 bài có Title/Creator/Date; Tag Selector hiện `CORE A`, `CORE2020 B`, `CORE2023 A`, ... Chụp bằng `Graphics.CopyFromScreen`.                                                                                                                                                                                         |
| `zotero_02_tag_filter.png`  | Tag `SJR Q1` được filter/tick trong Tag Selector; danh sách lọc còn đúng 5 bài đã gắn thẻ. Chụp bằng `PrintWindow` sau khi điều khiển UI qua UIA.                                                                                                                                                                                    |
| `zotero_03_metadata.png`    | Pane Item Details của bài `Exploring Data Splitting Strategies for the Evaluation of Recommendation Models`: Item Type `Conference Paper`, DOI `10.1145/3383313.3418479`, Proceedings Title (RecSys 2020), Publisher, Date, Series, Pages. Phần tóm tắt nằm ngoài khung chụp này.                                                           |
| `zotero_04_ieee_export.png` | Kết quả Quick Copy từ Zotero với IEEE CSL, dán vào Notepad để dễ đọc. Trích dẫn: `[1] Y. Ji, A. Sun, J. Zhang, and C. Li, "A Critical Study on Data Leakage in Recommender System Offline Evaluation," ACM Trans. Inf. Syst., vol. 41, no. 3, Feb. 2023, doi: 10.1145/3569930.` (chỉ xuống dòng để vừa khung, không sửa nội dung). |

Tất cả là ảnh chụp màn hình thật từ Zotero/Notepad; không ảnh dựng hay trích dẫn bịa.
`zotero_04_ieee_export.png` dùng Notepad vì menu ngữ cảnh của Zotero là popup riêng,
không nằm trong `PrintWindow` của cửa sổ chính; nội dung vẫn do Zotero Quick Copy
với style IEEE tạo ra.

## Dùng vào LaTeX

Trong `MauBaoCao_Latex_Test/chuong2.tex`, thay placeholder bằng:

```latex
\includegraphics[width=.8\linewidth]{figures/zotero_library_tags.png}
\includegraphics[width=.8\linewidth]{figures/zotero_02_tag_filter.png}
\includegraphics[width=.8\linewidth]{figures/zotero_03_metadata.png}
\includegraphics[width=.8\linewidth]{figures/zotero_04_ieee_export.png}
```

Mỗi hình cần caption + 2–3 câu mô tả đúng `huongdan` ở dòng 115 của
`MauBaoCao_Latex_Base/chuong2.tex`.

Ghi chú: `user.js` tạm thời dùng để mở rộng Tag Selector đã được xóa sau khi chụp.

## Minh chứng xếp hạng tra cứu web (thêm theo yêu cầu)

Các ảnh này chụp thật từ trình duyệt; **không** dựng ảnh, không sửa `chuong2.tex`.

| File                                 | Nguồn thật                                                                                  | Bài áp dụng |
| ------------------------------------ | --------------------------------------------------------------------------------------------- | -------------- |
| `rank_01_core_recsys.png`          | ICORE Conference Portal, trang RecSys: ICORE2026 A, CORE2023 A, CORE2020 B                    | 3, 4, 7, 9, 10 |
| `rank_02_ojr_tors_q1.png`          | OpenJournalRank, ACM Transactions on Recommender Systems, ISSN 2770-6699: OJR 2025 Q1, #3/195 | 2              |
| `rank_03_journalcompass_tois.png`  | JournalCompass, ACM Transactions on Information Systems: JCR Q1, JCI Q1, CiteScore Q1         | 1, 5, 8        |
| `rank_04_journalcompass_umuai.png` | JournalCompass, User Modeling and User-Adapted Interaction: JCR Q2, JCI Q2, CiteScore Q1      | 6              |

**Quan trọng về bài 2:** ảnh `rank_02_ojr_tors_q1.png` là xếp hạng **OJR (OpenJournalRank)**, trang ghi rõ "calculated independently of SCImago, Scopus and JCR quartiles". Không ghi nhầm thành SCImago Q1. SCImago và ACM Digital Library chặn browser bằng Cloudflare trong lần tra cứu này, nên không có ảnh chụp thật từ hai cổng đó; không tự tạo ảnh hay tự gán Q1.
