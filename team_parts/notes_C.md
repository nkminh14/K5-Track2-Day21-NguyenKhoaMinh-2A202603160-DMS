# Ghi chú ca khó & QC của Thành viên C (VTN) — Clip `g01-c3` & `g01-c3r`

- **Video `g01-c3` (`synthetic_rgb`, kịch bản `occlusion`, 480 frame):**
  - **Bẫy ngưỡng biên `15 frame = 0.5 s` (`15..29`):** Tài xế đeo kính gọng trong, nhắm mắt liên tục từ frame `15` đến `29` (đúng **15 frame** = `0.500 s`, trong khi quy tắc `eyes_closed` đòi hỏi `> 0.5 s` tức **`>= 16 frame`**). Ở lượt `before` đặt nhầm `eyes_closed_event=true` nên bị cờ `EVENT_DURATION`, đã sửa thành `false` ở lượt `after`.
  - **Chuỗi che khuất đa dạng & nhòe ảnh (`mask`, `blur`, `hand`, `sunglasses`):**
    - Khẩu trang kín (`70..99` và `349..381`): `mouth=occluded`, `yawn_event=unknown`, `review_reason=occlusion`, `can_review=true`.
    - Nhòe toàn khuôn mặt (`127..135`, 9 frame): không đủ căn cứ đọc trạng thái mắt/miệng/hướng nhìn → đặt `unknown`, `review_reason=blur`, bật `can_review=true` (sửa lỗi quên tick `can_review` ở lượt `before`).
    - Tay che mắt trái (`164..177`): `eye_left=occluded, eye_right=open` → tổng hợp `eye=occluded`, `eyes_closed_event=unknown`.
    - Kính râm đen đặc (`217..246`): `eye_left=occluded, eye_right=occluded, eye=occluded, gaze=unknown`, `eyes_closed_event=unknown, phone_event=unknown` (sửa lỗi để sót `eye=open` gây `EYE_AGGREGATE_MISMATCH` ở lượt `before`).
  - **Sự kiện ngáp đủ ngưỡng (`282..311`):** Mở miệng ngáp liên tục **30 frame** (`1.000 s >= 1.0 s`) → `yawn_event=true` tại `282`, kết thúc `false` tại `312`.
- **Ảnh landmark `c3` & ảnh thật LaPa `g01-c3r_lapa_3499930831_0.jpg`:**
  - `f00095` (khẩu trang): `songmui` giữ `p10, p11` `visible`, ước lượng `p12, p13` `occluded` (`mask`); toàn bộ `moingoai` và `moitrong` mất căn cứ đặt `outside` + `visibility_reason=mask` (sửa thiếu reason từ lượt `before`).
  - `f00170` (tay che mắt trái): `mattrai` ước lượng `occluded` + `hand`. `f00217` (kính râm đen đặc): `mattrai` và `matphai` mất hoàn toàn căn cứ đặt `outside` + `sunglasses` đúng ví dụ mục 4.3.
  - Ảnh thật `g01-c3r` (cô gái đeo kính tím cười há miệng lớn, tâm `(343, 394)`): tách rõ viền môi ngoài (`moingoai`) và viền lòng miệng trong quanh răng/lưỡi (`moitrong`); 3 điểm đuôi `longmayphai` (`p7..p9`) vướng tóc mái đặt `occluded` + `hair`.
