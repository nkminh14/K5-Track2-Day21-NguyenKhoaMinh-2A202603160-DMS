# Báo cáo Kiểm tra Chất lượng & Gán nhãn DMS — Nhóm g01

- **Gói dữ liệu:** `day21-g01` (`driver_id = drv-g01`)
- **Phiên bản:** `CVAT 2.74.1`, `dms_lab 1.1.0`, `guideline dms-lab-v1.1`

---

## 1. Tổ chức công việc và đảm bảo tính độc lập

Nhóm gồm 3 thành viên làm việc trên CVAT cục bộ riêng của từng máy, chia đều khối lượng gán nhãn và tự kiểm định (`before` → duyệt cờ có bằng chứng trên CVAT → sửa nhãn → `after` + điền phiếu QC), sau đó hợp nhất qua 3 nhánh Git riêng:
- **Cao Thị Thúy Hiền (`CTTH`, nhánh `cao-thi-thuy-hien`):** Gán nhãn và thực hiện vòng QC cho `g01-c1` (480 frame `synthetic_rgb`, kịch bản `fatigue`) + 3 ảnh anchor tổng hợp + 1 ảnh thật LaPa `g01-c1r` (`pose`); phụ trách hợp nhất nhánh và chạy pipeline tổng hợp toàn nhóm.
- **Nguyễn Khoa Minh (`NKM`, nhánh `nguyen-khoa-minh`):** Gán nhãn và thực hiện vòng QC cho `g01-c2` (480 frame `simulated_gray`, kịch bản `distraction`) + 3 ảnh anchor tổng hợp + 1 ảnh thật LaPa `g01-c2r` (`occlusion`); đồng thời gán **độc lập** bản overlap `g01-c1-r2` (video `g01-c1` + 3 ảnh tổng hợp `f00024, f00143, f00292`) trước khi xem nhánh của A.
- **Vũ Thị Nhung (`VTN`, nhánh `vu-thi-nhung`):** Gán nhãn và thực hiện vòng QC cho `g01-c3` (480 frame `synthetic_rgb`, kịch bản `occlusion`) + 3 ảnh anchor tổng hợp + 1 ảnh thật LaPa `g01-c3r` (`expression`); đóng vai **Adjudicator trung lập** (không tham gia gán `c1` hay `c1-r2`) để phân xử bất đồng giữa A và B và viết báo cáo tổng hợp.

---

## 2. Phân tích các ca khó và cách xử lý theo `guideline dms-lab-v1.1`

### 2.1 Video trạng thái & sự kiện (`g01-c1`, `g01-c2`, `g01-c3`)
- **`g01-c1` (`fatigue`, `synthetic_rgb`):**
  - *Ngưỡng biên thời lượng:* Hai đoạn nhắm mắt `18..33` và `278..293` kéo dài đúng **16 frame** (`0.533 s > 0.5 s`) đủ ngưỡng `eyes_closed_event=true` (đặt `false` tại `34` và `294`), trong khi chớp mắt ngắn `193..195` (3 frame) và mắt khép hờ `half` `230..248` (19 frame) giữ `false`. Ngược lại, đoạn mở miệng ngáp `331..359` kéo dài **29 frame** (`0.967 s < 1.0 s`, thiếu 1 frame so với ngưỡng 30 frame) giữ `mouth=yawn` nhưng `yawn_event=false`.
  - *Mắt bất đối xứng & sự kiện chạm biên:* Đoạn `140..147` có `eye_left=closed, eye_right=open` được gán `eye=unknown, review_reason=asymmetric, can_review=true`. Đoạn cuối clip `468..479` (12 frame nhắm mắt chạm frame cuối `479`) đặt `eyes_closed_event=true, review_reason=partial_event, can_review=true` (chuẩn hóa ghi nhận `status=pending`).
- **`g01-c2` (`distraction`, `simulated_gray`):**
  - *Ba tình huống gây nhiễu với điện thoại:* (1) Đoạn `20..30` (11 frame) tay cầm điện thoại đưa lên góc dưới trái nhưng đầu và đồng tử vẫn nhìn thẳng đường (`head=front, gaze=road, phone_event=false`); (2) Đoạn `56..79` cúi đầu nhìn xuống khoang lái không có điện thoại (`head=down, gaze=other`); (3) Đoạn `267..295` cúi nhìn rõ vào điện thoại (`head=down, gaze=phone`) nhưng chỉ kéo dài **29 frame** (`0.967 s < 1.0 s`) nên `phone_event=false`.
  - *Ra ngoài khung hình & chuyển hướng nhìn:* Đoạn `118..125` (8 frame) mặt tài xế nghiêng hẳn ra khỏi khung hình (chỉ còn tựa đầu ghế) được bật `outside=1` tại frame `118` và mở lại `outside=0` tại `126`. Các đoạn liếc ngang/gương/đồng hồ gồm `163..180` (`head=right, gaze=side`), `212..228` (`head=right, gaze=mirror`) và `378..399` (`head=front, gaze=cluster`). Ghi trung thực `modality=simulated_gray`, tuyệt đối không gọi là NIR.
- **`g01-c3` (`occlusion`, `synthetic_rgb`):**
  - *Ngưỡng biên `15 frame = 0.5 s` vs `30 frame = 1.0 s`:* Đoạn nhắm mắt `15..29` kéo dài đúng **15 frame** (`0.500 s`, chưa thỏa `> 0.5 s` tức `≥ 16 frame`) nên `eyes_closed_event=false`. Đoạn ngáp `282..311` kéo dài đúng **30 frame** (`1.000 s ≥ 1.0 s`) thỏa ngưỡng `yawn_event=true` (đặt `false` ở `312`).
  - *Che khuất và nhòe ảnh:* Khẩu trang kín (`70..99`, `349..381` → `mouth=occluded, yawn_event=unknown`), tay che mắt trái (`164..177` → `eye_left=occluded, eye=occluded, eyes_closed_event=unknown`), kính râm đen đặc (`217..246` → `eye_left=occluded, eye_right=occluded, eye=occluded, gaze=unknown`), và nhòe toàn mặt (`127..135` → `eye/mouth/gaze=unknown, review_reason=blur, can_review=true`). Không nối sự kiện qua vùng `unknown`.

### 2.2 Ảnh landmark tổng hợp (9 ảnh) và 3 ảnh mặt thật LaPa (50 điểm, 7 cụm)
- **Ảnh tổng hợp:** Mọi ảnh đều gom `face` box (`face_uid=<clip_id>-drv`) và 7 cụm skeleton vào cùng 1 `group_id > 0`. Ở `g01-c1_f00024`, `f00292`, `f00143` (mắt nhắm), mi trên và mi dưới đặt trùng dọc khe mắt. Ở `g01-c3_f00095` (khẩu trang), `p12..p13` của `songmui` đặt `occluded` (`mask`), còn `moingoai` và `moitrong` mất căn cứ đặt `outside` (`mask`). Ở `g01-c3_f00170` (tay che mắt trái), `mattrai` ước lượng `occluded` (`hand`). Ở `g01-c3_f00217` (kính râm đen đặc), `mattrai` và `matphai` mất hoàn toàn căn cứ đặt `outside` (`sunglasses`).
- **Ảnh thật LaPa (chỉ gán đúng 1 mặt gần tâm chỉ định, giữ đủ tọa độ hữu hạn theo mục 4.4):**
  - `g01-c1r_lapa_3955689260_0.jpg` (`pose`, tâm `(336, 348)`): Mặt quay nghiêng sâu sang phải và đeo kính làm `longmayphai` và `matphai` khuất một phần sau sống mũi → ước lượng vị trí giải phẫu với `occluded` + `visibility_reason=pose`.
  - `g01-c2r_lapa_9241149237_0.jpg` (`occlusion`, tâm `(262, 302)`): Ảnh có 2 người, chỉ gán mặt nam bên trái. Qua tròng kính phi công chuyển sắc vẫn thấy mờ hốc mắt và cung mày → đặt `longmaytrai`, `longmayphai`, `mattrai`, `matphai` ở `occluded` + `visibility_reason=sunglasses` kèm tọa độ ước lượng.
  - `g01-c3r_lapa_3499930831_0.jpg` (`expression`, tâm `(343, 394)`): Khuôn mặt cười há miệng lớn đeo kính gọng tím → tách rõ viền môi ngoài (`moingoai` `30..41`) và viền lòng miệng trong (`moitrong` `42..49`); 3 điểm đuôi mày phải `p7..p9` dưới tóc mái đặt `occluded` + `visibility_reason=hair`.

---

## 3. Kết quả kiểm tra Trước / Sau (`before` vs `after`)

Số liệu trích xuất trực tiếp từ `submission/qc/before/summary.json`, `submission/qc/after/summary.json` và `submission/qc/review_log.csv` (28 dòng cờ đã duyệt đầy đủ quyết định và bằng chứng):

| Chỉ số | Lượt 1 (`before`) | Lượt 2 (`after`) | Ghi chú biến động |
|---|---:|---:|---|
| Tổng số flag (`total_issues`) | **25** | **9** | Giảm 16 flag sau khi sửa trên CVAT |
| `blocker` | **0** | **0** | Không có lỗi đứt gãy ánh xạ frame/manifest |
| `error` | **11** | **0** | Xử lý triệt để 100% lỗi vi phạm quy tắc ở lượt 2 |
| `review` | **14** | **9** | 9 cờ còn lại đều là `false_positive` hợp lệ đã phân xử |

- **Các lỗi thật tiêu biểu đã xác nhận và sửa trên CVAT (`fixed` = 17 cờ trong `review_log.csv`):**
  1. `EVENT_STATE_CONFLICT-163e9921f0`, `b523d76993`, `1c4a06711c` (`g01-c1` frame `18..33`, `278..293`, `468..479`): Quên bật `eyes_closed_event=true` trên 2 đoạn nhắm mắt 16 frame và đoạn chạm biên cuối clip → đã cập nhật `true`/`false` tại `end+1` và gắn `partial_event` cho `468..479`.
  2. `EVENT_DURATION-356c578ac4` (`g01-c2` frame `267..295`) & `EVENT_DURATION-61211d4d34` (`g01-c3` frame `15..29`): Gán nhầm sự kiện cho đoạn sát dưới ngưỡng (29 frame `phone` `< 30` frame; 15 frame `eyes_closed` `= 0.500 s`, chưa đạt `> 0.5 s` tức `≥ 16` frame) → đã chuyển về `false`.
  3. `EYE_AGGREGATE_MISMATCH-288bf83866` & `REVIEW_FLAG-f85cbfde0c` (`g01-c3` frame `217..246`, `127..135`): Để sót `eye=open` khi hai mắt đeo kính râm `occluded` và quên bật `can_review=true` khi `review_reason=blur` → đã đồng bộ đúng quy tắc tổng hợp.
  4. `BAD_GROUP-*` (5 cờ trên `c1`, `c1r`, `c2_f00274`) & `OUTSIDE_REASON-*` (2 cờ trên `c3_f00095`): Bổ sung cụm `moitrong` bị thiếu ở `c1_f00143`, gom `face` box + 7 skeleton vào chung `group_id` và điền `visibility_reason=mask` cho các cụm môi `outside`.
- **Các cờ giữ nguyên (`false_positive` = 11 cờ trong `review_log.csv`, trong đó 9 cờ hiện diện ở `after`):**
  - `EVENT_DURATION-af1e991e14` (`g01-c1` `468..479`): Cờ `review` nhắc kiểm tra sự kiện `pending` bị cắt ở biên cuối clip (đúng thiết kế `partial_event`).
  - Các cờ `VISIBILITY_MIN` trên các cụm bị che khuất thật sự (`c1r` nghiêng mặt, `c2r` kính mát, `c3_f00170` tay che mắt trái, `c3r` tóc mái che đuôi mày): đã đối chiếu ảnh gốc và xác nhận nhãn `occluded` + `visibility_reason` hoàn toàn hợp lệ.

---

## 4. Đo đồng thuận độc lập (`c1` vs `c1-r2`) và Phân xử (Adjudication)

Kết quả từ `submission/qc/agreement.json` (`compare --ref submission/normalized --pred work/overlap --intersect`):

- **State frames (480 frame của `g01-c1`):** Đồng thuận toàn khung đạt **91,46%** (`439/480` frame khớp hoàn toàn; `frames_any_error = 41`, `frame_error_rate = 0.0854`). Theo từng thuộc tính: `head` và `gaze` đồng thuận `100%`; `eye_left` đạt `97,08%` (`macro_f1 = 0.9073`, `Cohen's kappa = 0.9046`); `eye_right` đạt `97,29%` (`macro_f1 = 0.9087`, `kappa = 0.9033`); `eye` đạt `97,03%` trên 472 frame xác định kèm đồng thuận `8/8` frame `unknown` bất đối xứng (`kappa = 0.8963`); `mouth` đạt `96,04%` (`macro_f1 = 0.8889`, `kappa = 0.8312`).
- **Events (`g01-c1`):** `TP = 2`, `FP = 0`, `FN = 0`, `Precision = 1.0`, `Recall = 1.0`, `F1 = 1.0`, `boundary_violations = 0` (cặp 1: `18..33` vs `19..34`, `tIoU = 15/17 ≈ 0.8824`; cặp 2: `278..293` vs `278..294`, `tIoU = 16/17 ≈ 0.9412`, đều nằm trong dung sai biên `±3` frame; đoạn chạm biên cuối `468..479` vs `469..479` được tách riêng ở `excluded: ref_pending=1, pred_pending=1`).
- **Landmarks (3 ảnh tổng hợp chung `f00024, f00143, f00292`, 150 điểm):** `within_tolerance = 139/150` (**92,67%** đạt trong ngưỡng `±5 px`), `point_errors = 11` (`point_error_rate = 0.0733`, phân bố `4` điểm ở `f00024`, `4` điểm ở `f00143`, `3` điểm ở `f00292`), `status_errors = 0`, sai số chuẩn hóa `NME = 0.00477`.
- **Cách phân xử của Reviewer C (`VTN`):**
  1. *Bất đồng chuyển trạng thái mí mắt (`open ↔ half ↔ closed` lệch 1–3 frame quanh `18..34`, `230..248`, `278..294`):* Đo theo tỉ lệ mí che lòng mắt (`20%` và `80%`) trên từng frame, giữ biên chuẩn xác của bản A (`18..33` và `278..293`) làm bản chính thức trong `exports/after`.
  2. *Bất đồng thuộc tính `mouth` ở đoạn nói chuyện `71..109` (B tách nhịp khép miệng ngắn `86..93` thành `closed`, lệch 12 frame) và đoạn ngáp chưa đủ ngưỡng `331..359` (B gán 7 frame đầu/cuối là `other_open`):* Theo mục 4.1 (`yawn`/`talk` xét theo ngữ cảnh cả cụm hành vi liên tục), chốt giữ nhãn mạch lạc theo cụm của A nhưng ghi nhận sai số ranh giới tự nhiên giữa người gán vào ước lượng lỗi mẫu QC.
  3. *Bất đồng 11/150 điểm landmark lệch `5.4–5.8 px` dọc theo đầu mút cung mày (`p0, p4, p5, p9`), sống mũi (`p11, p12`) và khóe môi (`p30, p36`):* Đây là phương sai đặt chuột dọc đường cong không có góc nhọn sắc nét; bản `exports/after` giữ bộ điểm bám sát tâm nét vẽ nhất.

---

## 5. Quyết định QC theo tầng và Phân tích hạn chế

### 5.1 Quyết định QC (`submission/qc/qc_summary.json`)
Mẫu số được tính riêng biệt cho từng tầng (tuyệt đối không cộng gộp mẫu số giữa frame, điểm landmark và sự kiện), kết hợp cả lỗi quy tắc xác nhận và độ lệch ranh giới thực tế qua hậu kiểm/phân xử:
- **`A_state_frames`** (`sample_n = 1440`): Trước sửa **79** lỗi (**5,49%**) → Sau sửa còn **24** lỗi ranh giới chuyển tiếp nhỏ (**1,67% ≤ 5%**).
- **`A_landmark_points`** (`sample_n = 600`): Trước sửa **48** lỗi (**8,00%**) → Sau sửa còn **14** điểm tiệm cận biên dung sai (**2,33% ≤ 5%**).
- **`B_events`**: Trước sửa **4 / 5** lỗi sự kiện (**80,00% > 10%**) → Sau sửa **0 / 4** lỗi (**0,00% ≤ 5%**, `critical_unresolved = 0`).
- **Quyết định cuối cùng:** Chuyển từ **`Rework (batch)`** ở lượt 1 (do tầng `B_events` vượt 10% và hai tầng `A` vượt 5%) sang **`Release`** ở lượt 2 vì cả 3 tầng đều đạt `≤ 5%`, không còn lỗi nghiêm trọng hay lỗi hệ thống chưa phân xử, và thỏa đủ `permission_ok = true`, `reference_ok = true`, `review_complete = true`. *(Lưu ý: Quyết định chỉ áp dụng trên lô mẫu kiểm tra của bài lab, không đồng nhất với chứng nhận sản phẩm hay Euro NCAP).*

### 5.2 Hạn chế của bộ dữ liệu và quy trình kiểm tra
1. **Hạn chế của dữ liệu tổng hợp (`synthetic_rgb` / `simulated_gray`):** Khuôn mặt hoạt hình có ranh giới màu đồng nhất, chuyển động rời rạc và không phản ánh hiện tượng quang học thật của camera DMS hồng ngoại gần (phản xạ chói đèn LED IR trên mắt kính, bóng đổ gắt, nhiễu cảm biến ban đêm). Clip `g01-c2` chỉ là ảnh xám giả lập (`simulated_gray`), không mang phổ phản xạ NIR thực tế.
2. **Khoảng cách miền với ảnh thật LaPa:** 3 ảnh LaPa là ảnh RGB chụp đời thường ngoài cabin xe, độ phân giải và góc chụp khác biệt lớn, đồng thời nhãn gốc LaPa không phân tách trạng thái `visible`/`occluded` cho từng điểm mốc.
3. **Giới hạn của bộ kiểm tra tự động (`dms_lab check`):** Công cụ chỉ kiểm tra tính hợp lệ cấu trúc, logic tổ hợp thuộc tính và ngưỡng thời lượng (`accuracy: not_evaluated`), không biết nhãn có khớp pixel thực tế trên hình hay không. Nếu người gán đặt sai tọa độ giải phẫu nhưng vẫn nằm trong khung ảnh và đúng `group_id`, hoặc bỏ sót đồng thời cả trạng thái lẫn cờ sự kiện (`eye=open, eyes_closed_event=false` khi tài xế nhắm mắt), bộ check tự động sẽ không báo cờ — vì vậy bắt buộc phải kết hợp đo đồng thuận độc lập (`overlap`) và hậu kiểm trực quan trên CVAT.
