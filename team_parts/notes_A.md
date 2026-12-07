# Ghi chú ca khó & QC của Thành viên A (CTTH) — Clip `g01-c1` & `g01-c1r`

- **Video `g01-c1` (`synthetic_rgb`, kịch bản `fatigue`, 480 frame):**
  - **Phân biệt ngưỡng thời lượng biên (16 frame & 29 vs 30 frame):**
    - Có 2 đoạn nhắm mắt kéo dài đúng **16 frame** (`18..33` và `278..293`, tương ứng `0.533 s > 0.5 s`) → đủ ngưỡng `eyes_closed_event = true` (kết thúc đặt `false` tại `end + 1` là frame `34` và `294`). Ngược lại, đoạn chớp mắt ngắn `193..195` (3 frame) và đoạn mắt khép nửa `half` (`230..248`, 19 frame) giữ `eyes_closed_event = false`.
    - Đoạn mở miệng ngáp `331..359` kéo dài **29 frame** (`0.967 s < 1.0 s`, thiếu 1 frame so với ngưỡng 30 frame) → giữ `mouth = yawn` nhưng `yawn_event = false` đúng theo định nghĩa ngưỡng.
  - **Mắt bất đối xứng (`140..147`):** Mắt trái nhắm (`eye_left = closed`) trong khi mắt phải mở (`eye_right = open`) → gán `eye = unknown`, `eyes_closed_event = unknown`, `review_reason = asymmetric`, `can_review = true`.
  - **Sự kiện chạm biên cuối clip (`468..479`):** Mắt nhắm liên tục 12 frame cho tới frame cuối `479` (< 16 frame nhưng bị cắt bởi biên clip) → đặt `eyes_closed_event = true`, `review_reason = partial_event`, `can_review = true` (chuẩn hóa ghi nhận `status = pending`, cờ `EVENT_DURATION` mức `review` là đúng thiết kế).
- **Ảnh landmark tổng hợp (`f00024`, `f00143`, `f00292`) & ảnh thật LaPa `g01-c1r_lapa_3955689260_0.jpg`:**
  - `f00024` và `f00292` có hai mắt nhắm, `f00143` có một mắt trái nhắm: đặt mí trên và mí dưới trùng dọc theo đường khe mắt nhắm (`visible`), không đảo thứ tự ID trái/phải theo ảnh.
  - Ảnh thật `g01-c1r` (tâm mặt `(336, 348)`): nhân vật đeo kính và quay mặt nghiêng lớn sang phải làm `longmayphai` (5 điểm) và `matphai` (8 điểm) bị khuất một phần sau sống mũi. Đặt tọa độ ước lượng giải phẫu ở trạng thái `occluded` kèm `visibility_reason = pose` (không đặt `outside` để giữ đủ 50 tọa độ đánh giá trên LaPa).
- **Tổng hợp vòng QC `before` → `after` của `c1`:**
  - Lượt `before` phát hiện 8 cờ (0 blocker, 7 error, 1 review): thiếu bật `eyes_closed_event` ở `18..33`, `278..293`, `468..479`; thiếu `review_reason=asymmetric` ở `140..147`; thiếu cụm `moitrong` ở `f00143` và chưa gom `group_id` trên 4 ảnh landmark.
  - Sau khi sửa trực tiếp trên CVAT, lượt `after` còn **0 blocker, 0 error**, chỉ còn 3 cờ mức `review` hợp lệ (`EVENT_DURATION` dạng `pending/partial_event` ở `468..479`, và 2 cờ `VISIBILITY_MIN` trên `longmayphai`, `matphai` của ảnh quay nghiêng `g01-c1r` đã đặt `occluded` + `visibility_reason = pose`), cả 3 đều đã được phân xử ghi `false_positive` kèm bằng chứng trong `review_A.csv`.
