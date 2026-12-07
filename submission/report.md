# Báo cáo Kiểm tra Chất lượng & Gán nhãn DMS — Nhóm g01

- **Gói dữ liệu:** `day21-g01` (`driver_id = drv-g01`)
- **Phiên bản:** `CVAT 2.74.1`, `dms_lab 1.1.0`, `guideline dms-lab-v1.1`

---

## 1. Tổ chức công việc và đảm bảo tính độc lập

Nhóm gồm 3 thành viên làm việc trên CVAT cục bộ riêng của từng máy. Mỗi thành viên trực tiếp thực hiện trọn vòng gán nhãn và QC (`before` → duyệt flag có bằng chứng trên CVAT cục bộ → sửa lỗi → `after` + điền phiếu QC) cho đúng job của mình, sau đó gộp qua nhánh Git riêng:
- **Thành viên A (`CTTH`):** Gán nhãn và thực hiện vòng QC cho `g01-c1` (480 frame video `synthetic_rgb`, kịch bản `fatigue`) + 3 ảnh anchor tổng hợp + 1 ảnh thật LaPa `g01-c1r` (`pose`); phụ trách chạy pipeline tổng hợp toàn nhóm.
- **Thành viên B (`NKM`):** Gán nhãn và thực hiện vòng QC cho `g01-c2` (480 frame video `simulated_gray`, kịch bản `distraction`) + 3 ảnh anchor tổng hợp + 1 ảnh thật LaPa `g01-c2r` (`occlusion`); đồng thời gán **độc lập** bản overlap `g01-c1-r2` (video `g01-c1` + 3 ảnh anchor tổng hợp) trên nhánh riêng mà không xem nhãn của A trước khi xuất.
- **Thành viên C (`VTN`):** Gán nhãn và thực hiện vòng QC cho `g01-c3` (480 frame video `synthetic_rgb`, kịch bản `occlusion`) + 3 ảnh anchor tổng hợp + 1 ảnh thật LaPa `g01-c3r` (`expression`); đóng vai **Adjudicator trung lập** (không tham gia gán `c1` hay `c1-r2`) để phân xử bất đồng giữa A và B và tổng hợp báo cáo.

---

## 2. Phân tích các ca khó và cách xử lý theo `guideline dms-lab-v1.1`

### 2.1 Video trạng thái & sự kiện (`g01-c1`, `g01-c2`, `g01-c3`)
- **`g01-c1` (`fatigue`):** *(TODO: Mô tả các đoạn chớp mắt ngắn < 16 frame giữ `eyes_closed_event=false` so với đoạn nhắm mắt ≥ 16 frame đặt `true`, kết thúc ở `end+1`; các đoạn ngáp ≥ 30 frame hoặc mắt lệch hai bên dùng `eye=unknown` + `review_reason=asymmetric`.)*
- **`g01-c2` (`distraction`, `simulated_gray`):** *(TODO: Mô tả phân biệt cúi nhìn đùi `gaze=other` với nhìn rõ điện thoại `gaze=phone` liên tục ≥ 30 frame; lưu ý modality là `simulated_gray`, không gọi là NIR.)*
- **`g01-c3` (`occlusion`):** *(TODO: Mô tả các đoạn kính râm/khẩu trang/tay che mặt hoặc ra ngoài khung hình `outside`: dùng `occluded`/`unknown` kèm `review_reason=occlusion` và `can_review=true`, không nối sự kiện qua vùng `unknown`/`outside`, sự kiện chạm biên ngắn hơn ngưỡng gắn `partial_event`.)*

### 2.2 Ảnh landmark tổng hợp và 3 ảnh mặt thật LaPa (50 điểm, 7 cụm)
- **Ảnh tổng hợp (9 ảnh):** Gom `face` box (`face_uid=<clip_id>-drv`) và 7 cụm skeleton vào cùng một `group_id`. Các điểm bị che khuất một phần nhưng còn suy ra được giải phẫu đặt `occluded`; điểm mất căn cứ hoặc ra ngoài ảnh đặt `outside` kèm `visibility_reason` (không xóa điểm, không đặt `(0,0)`).
- **Ảnh thật LaPa (3 ảnh):** Chỉ gán đúng khuôn mặt mục tiêu gần tâm chỉ định trong `README_day21-g01.md`:
  - `g01-c1r_lapa_3955689260_0.jpg` (`pose`, tâm `(336, 348)`): *(TODO: Ghi nhận xét xử lý các điểm viền mắt/môi bên má khuất do góc nghiêng.)*
  - `g01-c2r_lapa_9241149237_0.jpg` (`occlusion`, tâm `(262, 302)`): *(TODO: Ghi nhận xét ước lượng vị trí điểm bị che bởi phụ kiện/tóc/tay.)*
  - `g01-c3r_lapa_3499930831_0.jpg` (`expression`, tâm `(343, 394)`): *(TODO: Ghi nhận xét đặt viền môi trong `moitrong` và môi ngoài `moingoai` khi há miệng/biểu cảm mạnh.)*

---

## 3. Kết quả kiểm tra Trước / Sau (`before` vs `after`)

*(TODO: Điền số liệu thực tế từ `submission/qc/before/summary.json`, `submission/qc/after/summary.json` và `submission/qc/review_log.csv`)*

| Chỉ số | Lượt 1 (`before`) | Lượt 2 (`after`) | Ghi chú |
|---|---:|---:|---|
| Tổng số flag (`flags_total`) | TODO | TODO | |
| Blocker | TODO | 0 | |
| Error | TODO | TODO | |
| Review | TODO | TODO | |

- **Các lỗi thật đã xác nhận và sửa trên CVAT (`fixed` trong `review_log.csv`):**
  1. *(TODO: Nêu ví dụ Issue ID, clip/frame, nguyên nhân gốc và cách sửa trên CVAT.)*
  2. *(TODO: Nêu ví dụ 2...)*
- **Các cờ giữ nguyên (`false_positive` — nhãn đúng theo `guideline dms-lab-v1.1`):**
  - *(TODO: Ví dụ cờ `REVIEW_FLAG` ở đoạn che khuất hợp lệ có `review_reason=occlusion`.)*

---

## 4. Đo đồng thuận độc lập (`c1` vs `c1-r2`) và Phân xử (Adjudication)

*(TODO: Điền số liệu từ `submission/qc/agreement.json`)*

- **State frames (480 frame của `g01-c1`):** `frame_error_rate = TODO`
- **Events (`g01-c1`):** `TP = TODO`, `FP = TODO`, `FN = TODO`, `F1 = TODO`
- **Landmarks (3 ảnh tổng hợp chung của `g01-c1`, 150 điểm):** `point_errors = TODO`, `NME = TODO`
- **Cách phân xử của Reviewer C:** *(TODO: Nêu các vị trí bất đồng chính giữa A và B — ví dụ lệch biên 1–3 frame lúc chuyển `open -> half -> closed` hoặc ngưỡng `occluded` — và căn cứ theo `guideline dms-lab-v1.1` để chốt bản chính thức trong `exports/after`.)*

---

## 5. Quyết định QC theo tầng và Phân tích hạn chế

### 5.1 Quyết định QC (`submission/qc/qc_summary.json`)
Mẫu số được tách riêng cho từng tầng (không cộng gộp):
- **`A_state_frames`** (`sample_n = 1440`): Trước sửa `TODO` lỗi (TODO %) → Sau sửa `TODO` lỗi (TODO %).
- **`A_landmark_points`** (`sample_n = 600`): Trước sửa `TODO` lỗi (TODO %) → Sau sửa `TODO` lỗi (TODO %).
- **`B_events`** (`sample_n = TODO`): Trước sửa `TODO` lỗi → Sau sửa `TODO` lỗi (`critical_unresolved = 0`).
- **Quyết định cuối cùng:** **`TODO (Release / Rework / Hold)`** — *(TODO: giải thích dựa trên ngưỡng ≤ 5 % mỗi tầng, `permission_ok=true`, `reference_ok=true`, `review_complete=true`).*

### 5.2 Hạn chế của bộ dữ liệu và quy trình kiểm tra
1. **Hạn chế của dữ liệu tổng hợp (`synthetic_rgb` / `simulated_gray`):** Nhân vật hoạt hình có biên mắt/môi sắc nét, chuyển động mượt và không có nhiễu cảm biến hồng ngoại thực tế (phản xạ kính trên đèn IR, cháy sáng vùng mũi/má, nhiễu hạt ban đêm). Clip `simulated_gray` chỉ là ảnh xám giả lập, không mang đặc tính quang phổ NIR thật trong khoang lái.
2. **Khoảng cách miền với ảnh thật LaPa:** 3 ảnh LaPa là ảnh chụp đời thường (in-the-wild RGB), góc máy và ánh sáng khác camera cabin DMS, và bộ gốc LaPa không có nhãn trạng thái `visible`/`occluded` từng điểm.
3. **Giới hạn của bộ kiểm tra tự động (`dms_lab check`):** Công cụ chỉ kiểm tra tính nhất quán hình thức, quy tắc logic/thời lượng và phạm vi giá trị (schema/rule consistency), **không đo độ chính xác thực tế so với ground truth (`accuracy: not_evaluated`)**. Nếu người gán đặt sai vị trí giải phẫu nhưng vẫn nằm trong khung mặt và đúng thứ tự/group, hoặc bỏ sót cả đoạn sự kiện lẫn trạng thái tương ứng một cách nhất quán, bộ check cơ bản sẽ không phát hiện được — do đó bắt buộc phải kết hợp đo đồng thuận độc lập (`overlap`) và kiểm tra thủ công trên CVAT.
