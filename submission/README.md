# Day 21 Submission — Nhóm g01 (DMS Annotation & Quality Lab)

## Phiên bản công cụ và tài liệu
- **Phiên bản:** `CVAT 2.74.1`, `dms_lab 1.1.0`, `guideline dms-lab-v1.1`
- **Gói dữ liệu:** `day21-g01` (`driver_id = drv-g01`)

## Lệnh tái lập kết quả (Reproducibility)

Các lệnh `python -m dms_lab` nhóm đã chạy từ gốc repo trên các bản ZIP annotations-only đã làm sạch thông tin cá nhân:

```powershell
# 1. Kiểm tra dữ liệu và môi trường
python -m dms_lab prepare --manifest data/manifests/clips.csv --out data/prepared --seed 21
python -m dms_lab preflight --config config/lab.yaml --cvat on

# 2. Tạo task trên CVAT cá nhân của từng thành viên (dry-run trước, sau đó --apply)
python -m dms_lab create-tasks --clips c1 --apply
python -m dms_lab create-tasks --clips c2 --apply
python -m dms_lab create-tasks --clips c3 --apply
python -m dms_lab create-tasks --clips c1 --replica 2 --apply

# 3. Xuất annotations-only từ CVAT cục bộ (tắt Save images, làm sạch <owner>/<assignee>)
python -m dms_lab export --out exports/before
python -m dms_lab export --out exports/after
python -m dms_lab export --replica 2 --out exports/overlap

# 4. Chuẩn hóa và kiểm tra lượt đầu (before)
python -m dms_lab normalize --input submission/exports/before --out work/before --manifest submission/manifest
python -m dms_lab check --input work/before --out submission/qc/before

# 5. Chuẩn hóa và kiểm tra sau khi review & sửa trên CVAT (after)
python -m dms_lab normalize --input submission/exports/after --out submission/normalized --manifest submission/manifest
python -m dms_lab check --input submission/normalized --out submission/qc/after

# 6. Đo độ đồng thuận độc lập trên phần giao (c1 vs c1-r2)
python -m dms_lab normalize --input submission/exports/overlap --out work/overlap --manifest submission/manifest
python -m dms_lab compare --ref submission/normalized --pred work/overlap --intersect --out submission/qc/agreement.json

# 7. Ra quyết định QC trước/sau theo tầng và sinh phiếu QC
python -m dms_lab qc --form-template submission/qc/qc_form.csv --manifest submission/manifest
python -m dms_lab qc --input qc/qc_input_after.yaml --before qc/qc_input_before.yaml --out submission/qc/qc_summary.json
```

## Bảng đóng góp thành viên

| Thành viên | Nhánh Git | Vai trò | Đóng góp |
|---|---|---|---|
| A — Cao Thị Thúy Hiền (`CTTH`) | `cao-thi-thuy-hien` | Data Engineer / QC, Annotator `c1` | Gán nhãn `face_state` & 50 điểm landmark cho `g01-c1` và ảnh thật `g01-c1r`; tự review 11 cờ lỗi, sửa trên CVAT và điền phiếu QC cho `c1`; hợp nhất 3 nhánh và chạy pipeline tổng hợp (`normalize`, `check`, `compare`, `qc`). |
| B — Nguyễn Khoa Minh (`NKM`) | `nguyen-khoa-minh` | Chủ fork, Annotator `c2`, Overlap `c1-r2` | Quản lý fork nhóm; gán nhãn `face_state` & 50 điểm landmark cho `g01-c2` và ảnh thật `g01-c2r`; review 8 cờ lỗi, sửa trên CVAT và điền phiếu QC cho `c2`; gán độc lập bản overlap `g01-c1-r2` (video + 3 ảnh tổng hợp) để đo đồng thuận. |
| C — Vũ Thị Nhung (`VTN`) | `vu-thi-nhung` | Annotator `c3`, Adjudicator, Report | Gán nhãn `face_state` & 50 điểm landmark cho `g01-c3` và ảnh thật `g01-c3r`; review 9 cờ lỗi, sửa trên CVAT và điền phiếu QC cho `c3`; phân xử bất đồng độc lập giữa `c1` và `c1-r2`, tổng hợp số liệu và viết `report.md`. |
