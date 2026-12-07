# Hướng dẫn Làm Nhóm 3 Người qua Git (Mỗi người tự QC Job của mình) — Gói `day21-g01`

Quy trình này tối ưu để **mỗi người làm trọn gói 1 mạch từ Gán nhãn → QC (`before` / review / sửa / `after` / phiếu QC) ngay trên máy của mình** (nơi link CVAT trong `report.html` mở đúng frame trực tiếp), rồi **chỉ cần `git push` 1 lần duy nhất** trên nhánh riêng — hoàn toàn không phải chờ nhau qua nhiều vòng và **không bao giờ đụng độ (conflict) file Git**!

---

## 0. Chuẩn bị 1 lần trên máy của mỗi thành viên

> **Tuyệt đối không đẩy lên Git:** File `day21-g01-package.zip`, thư mục `data/` (chứa video & ảnh thật LaPa) và file `.env` chỉ để trên máy cá nhân. Gửi `day21-g01-package.zip` qua Zalo/Drive nội bộ nhóm.

```powershell
git clone https://github.com/nkminh14/K5-Track2-Day21-NguyenKhoaMinh-2A202603160-DMS.git
cd K5-Track2-Day21-NguyenKhoaMinh-2A202603160-DMS
git config user.name "MA_HIEN_THI_CUA_BAN"
git config user.email "hiwn1222@gmail.com"

Expand-Archive -LiteralPath 'day21-g01-package.zip' -DestinationPath '.'
python -m venv .venv
$env:Path = "$((Resolve-Path '.venv\Scripts').Path);$env:Path"
python -m pip install -r requirements.txt
Copy-Item -LiteralPath '.env.example' -Destination '.env'
# Mở .env điền CVAT_TOKEN (hoặc CVAT_USER + CVAT_PASSWORD của CVAT localhost:8080), lưu lại rồi chạy:
python -m dms_lab prepare --manifest data/manifests/clips.csv --out data/prepared --seed 21
python -m dms_lab preflight --config config/lab.yaml --cvat on
```
*(Chỉ tiếp tục khi báo `0 FAIL` và `[PASS] CVAT auth`.)*

---

## 1. Bảng phân vai (Mỗi người làm trọn gói Gán nhãn + QC Job của mình)

| Vai | Mã thành viên | Nhánh Git | Job gán nhãn & tự QC từ A → Z | Các tệp riêng của vai (không đụng người khác) |
|---|---|---|---|---|
| **A** | **CTTH** | `cao-thi-thuy-hien` | **`c1`** (`g01-c1` video + 3 ảnh tổng hợp + ảnh thật `g01-c1r`) + chạy lệnh gộp `finalize` cuối | `team_parts/review_A.csv`, `team_parts/qc_form_A.csv`, `team_parts/notes_A.md` |
| **B** | **NKM** *(chủ fork)* | `nguyen-khoa-minh` | 1) **`c2`** (`g01-c2` video + 3 ảnh tổng hợp + ảnh thật `g01-c2r`)<br>2) **Overlap `c1-r2`** (video `g01-c1` + 3 ảnh tổng hợp — **không xem bài của A trước khi xong**) | `team_parts/review_B.csv`, `team_parts/qc_form_B.csv`, `team_parts/notes_B.md` |
| **C** | **VTN** | `vu-thi-nhung` | **`c3`** (`g01-c3` video + 3 ảnh tổng hợp + ảnh thật `g01-c3r`) + hoàn thiện `submission/report.md` & phân xử `c1` vs `c1-r2` | `team_parts/review_C.csv`, `team_parts/qc_form_C.csv`, `team_parts/notes_C.md` |

---

## 2. Lệnh làm trọn gói của từng thành viên (Push 1 lần là xong việc cá nhân)

### Thành viên A (`CTTH` — Clip `c1`, nhánh `cao-thi-thuy-hien`)
```powershell
git checkout -b cao-thi-thuy-hien

# Bước 1: Tạo task c1 trên CVAT local
python scripts/team_workflow.py tasks --role A          # xem dry-run
python scripts/team_workflow.py tasks --role A --apply  # tạo task trên CVAT

# Bước 2: Mở http://localhost:8080 gán c1 lần 1 -> bấm Save -> xuất & kiểm tra BEFORE:
python scripts/team_workflow.py pack --role A --stage before

# Bước 3: Tự QC job c1 ngay trên máy bạn:
#   - Mở reports/self_a_before/report.html (bấm link mở thẳng đúng frame trên CVAT máy bạn!)
#   - Mở team_parts/review_A.csv: điền ít nhất 1–2 dòng flag với đủ cột:
#       + status: fixed (lỗi thật đã sửa), confirmed (lỗi thật chưa sửa), false_positive (nhãn đúng), hoặc unresolved
#       + decision: ghi ngắn quyết định xử lý
#       + evidence_ref: ghi rõ frame/điểm và bằng chứng đã xem trên CVAT
#   - Mở CVAT sửa các lỗi thật của c1 -> bấm Save -> xuất bản AFTER:
python scripts/team_workflow.py pack --role A --stage after

# Bước 4: Điền phiếu QC và ghi chú ca khó của c1:
#   - Mở team_parts/qc_form_A.csv: điền cột result (pass / fail / n/a) và evidence cho g01-c1 & g01-c1r
#   - Mở team_parts/notes_A.md: ghi vài gạch đầu dòng các ca khó gặp ở g01-c1 & g01-c1r

# Bước 5: Tự kiểm tra hoàn tất & đẩy lên Git:
python scripts/team_workflow.py check-member --role A
git add submission/exports/before submission/exports/after team_parts/review_A.csv team_parts/qc_form_A.csv team_parts/notes_A.md
git commit -m "member A: complete c1 labels and self-QC"
git push -u origin cao-thi-thuy-hien
```

---

### Thành viên B (`NKM` — Clip `c2` + Overlap `c1-r2`, nhánh `nguyen-khoa-minh`)
> **Quy tắc độc lập:** Không mở xem nhánh `cao-thi-thuy-hien` cho tới khi bạn đã xuất xong `overlap`!

```powershell
git checkout -b nguyen-khoa-minh

# Bước 1: Tạo task c2 và c1-r2 trên CVAT local
python scripts/team_workflow.py tasks --role B          # xem dry-run
python scripts/team_workflow.py tasks --role B --apply  # tạo task c2 + c1-r2

# Bước 2: Mở http://localhost:8080 gán c2 lần 1 (và gán độc lập c1-r2) -> bấm Save -> xuất BEFORE + OVERLAP:
python scripts/team_workflow.py pack --role B --stage before
python scripts/team_workflow.py pack --role B --stage overlap

# Bước 3: Tự QC job c2 ngay trên máy bạn:
#   - Mở reports/self_b_before/report.html
#   - Mở team_parts/review_B.csv: điền ít nhất 1–2 dòng flag (status, decision, evidence_ref)
#   - Mở CVAT sửa các lỗi thật của c2 -> bấm Save -> xuất bản AFTER:
python scripts/team_workflow.py pack --role B --stage after

# Bước 4: Điền team_parts/qc_form_B.csv (cho g01-c2 & g01-c2r) và team_parts/notes_B.md

# Bước 5: Tự kiểm tra hoàn tất & đẩy lên Git:
python scripts/team_workflow.py check-member --role B
git add submission/exports/before submission/exports/after submission/exports/overlap team_parts/review_B.csv team_parts/qc_form_B.csv team_parts/notes_B.md
git commit -m "member B: complete c2 labels, self-QC, and c1-r2 overlap"
git push -u origin nguyen-khoa-minh
```

---

### Thành viên C (`VTN` — Clip `c3`, nhánh `vu-thi-nhung`)
```powershell
git checkout -b vu-thi-nhung

# Bước 1: Tạo task c3 trên CVAT local
python scripts/team_workflow.py tasks --role C          # xem dry-run
python scripts/team_workflow.py tasks --role C --apply  # tạo task c3

# Bước 2: Mở http://localhost:8080 gán c3 lần 1 -> bấm Save -> xuất BEFORE:
python scripts/team_workflow.py pack --role C --stage before

# Bước 3: Tự QC job c3 ngay trên máy bạn:
#   - Mở reports/self_c_before/report.html
#   - Mở team_parts/review_C.csv: điền ít nhất 1–2 dòng flag (status, decision, evidence_ref)
#   - Mở CVAT sửa các lỗi thật của c3 -> bấm Save -> xuất bản AFTER:
python scripts/team_workflow.py pack --role C --stage after

# Bước 4: Điền team_parts/qc_form_C.csv (cho g01-c3 & g01-c3r) và team_parts/notes_C.md

# Bước 5: Tự kiểm tra hoàn tất & đẩy lên Git:
python scripts/team_workflow.py check-member --role C
git add submission/exports/before submission/exports/after team_parts/review_C.csv team_parts/qc_form_C.csv team_parts/notes_C.md
git commit -m "member C: complete c3 labels and self-QC"
git push -u origin vu-thi-nhung
```

---

## 3. Bước chốt cuối cùng (khi cả 3 nhánh `cao-thi-thuy-hien`, `nguyen-khoa-minh`, `vu-thi-nhung` đã push xong)

1. **A (`CTTH`)** gộp cả 3 nhánh vào `main` và chạy **1 lệnh `finalize` duy nhất** (tự động ghép `review_A/B/C.csv` → `submission/qc/review_log.csv`, ghép `qc_form_A/B/C.csv` → `submission/qc/qc_form.csv`, sinh `normalized/`, `qc/before/`, `qc/after/`, `agreement.json`, `qc_summary.json`):
   ```powershell
   git checkout main
   git fetch origin
   git merge origin/cao-thi-thuy-hien origin/nguyen-khoa-minh origin/vu-thi-nhung
   python scripts/team_workflow.py finalize
   ```
2. Điền nốt số liệu tổng hợp (từ `submission/qc/before/summary.json`, `submission/qc/after/summary.json`, `submission/qc/agreement.json`, `submission/qc/qc_summary.json` và `team_parts/notes_A/B/C.md`) vào **`submission/report.md`** (xóa hết chữ `TODO`), rồi chạy lại `python scripts/team_workflow.py finalize` để xác nhận `[PASS]`.
3. **Commit `submission/`, push và gắn tag nộp bài:**
   ```powershell
   git add -- submission
   git diff --cached --name-only
   git commit -m "Day 21 submission"
   git push origin main
   git tag day21-submission
   git push origin day21-submission
   ```
   Nộp link fork public có tag `day21-submission` lên LMS trước **23:59 giờ Việt Nam**.

---

## 4. Tóm tắt nhanh các quy tắc gán nhãn dễ mất điểm nhất (Gói `g01`)

1. **Video (`face_state`):**
   - Chỉ vẽ **1 rectangle track** cho tài xế suốt clip: `role=driver`, `driver_id=drv-g01`.
   - Trái/phải tính **theo ảnh**.
   - `eye` tổng hợp: 1 mắt `occluded` → `occluded`; 1 mắt `unknown` → `unknown`; 1 mắt `closed` + 1 mắt `open/half` → **`eye=unknown` + `review_reason=asymmetric` + bật `can_review`**.
   - Bất kỳ trường nào `unknown`/`occluded` → bắt buộc chọn `review_reason != none` và bật `can_review`.
   - Mặt ra khỏi khung hình → bật **Outside** trên CVAT.
   - **Ngưỡng Event (30 fps):** đặt `true` tại `start`, đặt **`false` tại `end + 1`** (`n = end - start + 1`):
     - `eyes_closed_event`: `eye=closed` liên tục **≥ 16 frame** (15 frame vẫn để `false`).
     - `yawn_event`: `mouth=yawn` liên tục **≥ 30 frame**.
     - `phone_event`: `gaze=phone` liên tục **≥ 30 frame** (cúi đầu nhìn đùi không thấy điện thoại là `gaze=other`).
     - Che khuất không thấy bằng chứng → event = `unknown`. Chạm biên đầu/cuối clip mà ngắn hơn ngưỡng → đặt `true` + `review_reason=partial_event`.
2. **Ảnh Landmark (50 điểm, 7 cụm):**
   - Vẽ 1 box `face` (`role=driver`, `face_uid=<clip_id>-drv`, ví dụ `g01-c1-drv` hoặc `g01-c1r-drv`) + 7 cụm skeleton (`longmaytrai` 0–4, `longmayphai` 5–9, `songmui` 10–13, `mattrai` 14–21, `matphai` 22–29, `moingoai` 30–41, `moitrong` 42–49), rồi **Group tất cả chung 1 `group_id`**.
   - Điểm ngoài ảnh hoặc mất căn cứ → đặt **`outside`** + điền `visibility_reason` cho cụm (**không xóa điểm, không đặt `(0,0)`**).
   - **3 ảnh mặt thật LaPa của gói `g01`** — chỉ gán đúng **1 khuôn mặt** gần tâm sau:
     - **A (`c1`):** `g01-c1r_lapa_3955689260_0.jpg` — tâm `(336, 348)`, rộng ~189 px
     - **B (`c2`):** `g01-c2r_lapa_9241149237_0.jpg` — tâm `(262, 302)`, rộng ~205 px
     - **C (`c3`):** `g01-c3r_lapa_3499930831_0.jpg` — tâm `(343, 394)`, rộng ~302 px
