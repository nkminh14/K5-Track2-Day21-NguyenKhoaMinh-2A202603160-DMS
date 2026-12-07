# Ghi chú ca khó & QC của Thành viên B (NKM) — Clip `g01-c2`, `g01-c2r` & Overlap `c1-r2`

- **Video `g01-c2` (`simulated_gray`, kịch bản `distraction`, 480 frame):**
  - **Bẫy điện thoại xuất hiện nhưng chưa nhìn (`20..30`) vs cúi nhìn đùi không điện thoại (`56..79`) vs nhìn điện thoại sát ngưỡng (`267..295`):**
    - Ở `20..30` (11 frame), bàn tay cầm điện thoại đưa lên góc dưới trái nhưng đầu và đồng tử vẫn nhìn thẳng đường (`head=front, gaze=road`) → `phone_event=false`.
    - Ở `56..79`, tài xế cúi đầu và nhìn xuống nhưng **không có điện thoại** trong khung hình → gán `head=down, gaze=other` đúng mục 4.1.
    - Ở `267..295`, tài xế cúi nhìn rõ vào điện thoại (`head=down, gaze=phone`), nhưng thời lượng chỉ kéo dài **29 frame** (`0.967 s < 1.0 s`, thiếu 1 frame so với ngưỡng `>= 30` frame). Lượt `before` gán nhầm `phone_event=true` bị cờ `EVENT_DURATION`, đã sửa về `false` ở lượt `after`.
  - **Mặt rời khỏi khung hình (`118..125`, 8 frame):** Tài xế nghiêng hẳn ra ngoài góc dưới phải (chỉ còn tựa đầu ghế xám đậm ở giữa) → bật keyframe `outside=1` tại frame `118` và mở lại `outside=0` tại frame `126`.
  - **Quay đầu sang phải & liếc bảng đồng hồ:** Đoạn `163..180` (`head=right, gaze=side`), `212..228` (`head=right, gaze=mirror`) và `378..399` (`head=front, gaze=cluster` khi đồng tử hạ thấp nhìn cụm đồng hồ). Lưu ý ghi đúng `modality=simulated_gray`, không gọi là NIR.
- **Ảnh landmark `c2` & ảnh thật LaPa `g01-c2r_lapa_9241149237_0.jpg`:**
  - Sửa lỗi quên gom `group_id` trên ảnh `g01-c2_f00274.png` từ lượt `before`.
  - Ảnh thật `g01-c2r` có 2 người đeo kính mát: chỉ gán khuôn mặt nam bên trái có tâm gần `(262, 302)`. Vì tròng kính phi công có độ trong chuyển sắc vẫn nhìn mờ được hốc mắt và cung mày, đặt 4 cụm `longmaytrai`, `longmayphai`, `mattrai`, `matphai` ở `occluded` + `visibility_reason=sunglasses` kèm tọa độ ước lượng (không đặt `outside` để tránh mất điểm vị trí LaPa theo mục 4.4).
- **Bản gán độc lập `c1-r2` (overlap):** Hoàn thành và xuất `day21-g01-state-g01-c1-r2.zip` + `day21-g01-landmark-g01-c1-r2.zip` độc lập trước khi gộp nhánh.
