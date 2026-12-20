# NHÓM 05 – TIỂU LUẬN CẤU TRÚC VÀ CƠ SỞ DỮ LIỆU

## 1. Giới thiệu dự án

**Đề tài:** Phân tích hành vi khách hàng và phát hiện điểm nghẽn 
nhằm tối ưu tỷ lệ chuyển đổi trên website thương mại điện tử 
ngành mỹ phẩm.

- Trường: Đại học Kinh tế TP. Hồ Chí Minh (UEH)
- Học phần: Cấu trúc và Cơ sở dữ liệu
- Giảng viên: TS. Võ Văn Hải

**Mục tiêu:** Phân tích hành vi khách hàng, xác định điểm nghẽn 
trong hành trình mua hàng và đề xuất các giải pháp cải thiện 
tỷ lệ chuyển đổi (CRO).

## 2. Câu hỏi kinh doanh

- **Q1:** Giai đoạn nào trong hành trình mua hàng có tỷ lệ 
  rời bỏ cao nhất?
- **Q2:** Những phiên truy cập nào có nguy cơ không chuyển đổi?
- **Q3:** Phân khúc khách hàng nào cần ưu tiên cải thiện 
  chuyển đổi?

## 3. Nguồn dữ liệu

Thời gian nghiên cứu: 01/01/2020 – 29/02/2020.

| Nguồn | Quy mô | Vai trò |
|---|---|---|
| Cosmetics Shop – Kaggle | 8.421.434 dòng × 9 cột | Phân tích hành vi và chuyển đổi |
| Wikimedia Pageviews API | 180 dòng × 7 cột | Bổ sung bối cảnh quan tâm đến mỹ phẩm |

## 4. Cấu trúc dự án

| File / Thư mục | Nội dung |
|---|---|
| 01_thu_thap.ipynb | Thu thập dữ liệu |
| 02_lam_sach.ipynb | Làm sạch, biến đổi và kết hợp dữ liệu |
| 03_eda_truc_quan.ipynb | Khám phá và trực quan hóa dữ liệu |
| 04_mo_hinh.ipynb | Phân lớp và phân cụm |
| utils.py | Các hàm dùng chung |
| requirements.txt | Thư viện và phiên bản sử dụng |
| data/raw/ | Dữ liệu gốc |
| data/processed/ | Dữ liệu sau xử lý |
| Nhom05_BaoCao.pdf | Báo cáo tiểu luận |
| Nhom05_Slide.pdf | Slide thuyết trình |
| PhanCong_DanhGiaCheo.xlsx | Phân công và đánh giá đóng góp |

## 6. Kết quả chính

- **Q1:** 86,13% phiên có xem và thêm giỏ nhưng không mua hàng.
- **Q2:** Decision Tree xác định nhóm phiên nguy cơ cao có 
  tỷ lệ không mua thực tế đạt 96,74%.
- **Q3:** Phân khúc cần ưu tiên chiếm 52,32% người dùng 
  nhưng tỷ lệ mua chỉ đạt 2,52%.

Kết quả hỗ trợ đề xuất cải thiện trải nghiệm mua hàng, 
cá nhân hóa và tối ưu chiến dịch Marketing.

## 7. Thành viên

| Thành viên | Phụ trách chính |
|---|---|
| Nguyễn Phạm Diễm My (Leader) | Thu thập, phân lớp, tổng hợp báo cáo |
| Nguyễn Thanh Phương | Làm sạch dữ liệu, phân cụm |
| Nguyễn Hoàng Đăng Khôi | EDA, Dashboard, kiểm tra tái lập |

Dự án được thực hiện phục vụ mục đích học tập. 
Việc sử dụng AI được khai báo tại Phụ lục B của báo cáo.
