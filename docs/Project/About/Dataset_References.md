
Dưới đây là các **tập dữ liệu công khai về ảnh nội soi/soi tai** phù
hợp cho bài toán AI y khoa như phân loại bệnh tai, phát hiện viêm tai giữa,
phân đoạn màng nhĩ.

| **Tên dataset**                                                                  | **Nguồn**                           | **Quy mô / nhãn**                                                   | **Phù hợp để làm gì** |
| --------------------------------------------------------------------------------------- | ------------------------------------------ | --------------------------------------------------------------------------- | --------------------------------- |
| **Otoscopic Image Dataset**                                                       | Kaggle                                     | Khoảng **3.000 ảnh soi tai** ,                                      |                                   |
| chia thành**5 tình trạng bệnh lý**                                           | Phân loại bệnh tai từ ảnh soi tai,    |                                                                             |                                   |
| phù hợp để bắt đầu thử CNN/ViT.                                                 |                                            |                                                                             |                                   |
| **Tympanic membrane / eardrum dataset                                                   |                                            |                                                                             |                                   |
| / otitis media**                                                                        | Kaggle                                     | **956 ảnh otoscope** , được đánh giá bởi **3 bác sĩ Tai     |                                   |
| Mũi Họng** ; có nhãn như normal, otitis media, earwax…                            | Phân loại màng nhĩ bình thường/bất |                                                                             |                                   |
| thường, viêm tai giữa.                                                              |                                            |                                                                             |                                   |
| **Ear imagery database**                                                          | Figshare                                   | **880 ảnh** , gồm 4 nhóm:**Normal ear, Earwax                      |                                   |
| plug, Myringosclerosis, Chronic otitis media**                                          | Phân loại bệnh tai ngoài và tai       |                                                                             |                                   |
| giữa; dataset khá phổ biến trong nghiên cứu.                                      |                                            |                                                                             |                                   |
| **eardrum.zip**                                                                   | Figshare                                   | **282 ảnh otoscope** , thu thập tại Van Akdamar Hospital,          |                                   |
| Thổ Nhĩ Kỳ                                                                           | Dataset nhỏ, dùng thử nghiệm nhanh     |                                                                             |                                   |
| hoặc kiểm tra mô hình.                                                              |                                            |                                                                             |                                   |
| **OtoMatch / Ohio dataset**                                                       | Zenodo, được Microsoft repo dẫn lại   | Dataset công khai về ảnh màng nhĩ,                                     |                                   |
| gồm các nhóm như**Effusion, Normal, Tube**                                    | Truy hồi ảnh y khoa, phân loại bệnh   |                                                                             |                                   |
| tai giữa, kiểm tra độ khái quát mô hình. Microsoft repo có hướng dẫn tải 3 |                                            |                                                                             |                                   |
| public datasets: Chile, Ohio, Türkiye.                                                 |                                            |                                                                             |                                   |
| **Sumotosima / OCASD**                                                            | GitHub                                     | **500 ảnh otoscopic** , **5 nhóm** , có nhãn lớp và phần |                                   |
| mô tả/tóm tắt do bác sĩ Tai Mũi Họng gán                                       | Rất phù hợp nếu muốn làm bài toán  |                                                                             |                                   |
| mới hơn: vừa phân loại ảnh, vừa sinh mô tả y khoa. Repo có fileSumotosima     |                                            |                                                                             |                                   |
| Data.zip.                                                                               |                                            |                                                                             |                                   |
| **Dresden in vivo OCT Dataset of the                                                    |                                            |                                                                             |                                   |
| Middle Ear — DIOME**                                                                   | Nature Scientific Data                     | **43 OCT volumes**từ tai giữa, có segmentation cho**màng          |                                   |
| nhĩ, xương búa, xương đe, xương bàn đạp, promontory**                       | Không phải ảnh otoscope 2D thông       |                                                                             |                                   |
| thường, nhưng rất tốt cho bài toán **segmentation / 3D / OCT tai giữa** . |                                            |                                                                             |                                   |

**Nên chọn theo mục tiêu nghiên cứu:**

Nếu bạn muốn làm  **phân loại bệnh tai từ ảnh soi tai** , nên bắt đầu
với:

 **Kaggle Otoscopic Image Dataset** ,  **Kaggle Eardrum 956 ảnh** , hoặc  **Ear
imagery database 880 ảnh** .
