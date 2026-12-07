"""Team Git workflow helper for Day 21 DMS Lab (3-member group g01, self-QC per job).

Workflow:
- Each member (A, B, C) labels AND performs full QC (before -> review_X.csv -> fix -> after + qc_form_X.csv)
  for their own assigned clip right on their own CVAT machine, then pushes once on their branch.
- Leader A merges all 3 branches and runs ``finalize`` to merge exports, review logs, QC forms, agreement,
  and QC summary into ``submission/``.

Respects AGENTS.md & SUBMISSION.md:
- Never writes to CVAT without an explicit ``--apply`` flag (dry-run by default).
- Raw CVAT exports are written to new timestamped folders under ``exports/`` and never modified in place.
- Copies written into ``submission/exports/<stage>/`` have ``<owner>``/``<assignee>`` PII stripped and are
  verified to contain only XML (no images/videos, no email addresses).
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import subprocess
import sys
import zipfile
from datetime import date, datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

GROUP_PREFIX = "day21-g01"
GROUP_ID = "g01"

ROLE_REVIEWER: dict[str, str] = {
    "A": "A (CTTH)",
    "B": "B (NKM)",
    "C": "C (VTN)",
}

ROLE_OWN_CLIPS: dict[str, set[str]] = {
    "A": {"g01-c1", "g01-c1r"},
    "B": {"g01-c2", "g01-c2r"},
    "C": {"g01-c3", "g01-c3r"},
}

ROLE_CLIPS: dict[str, list[tuple[str, int]]] = {
    "A": [("c1", 1)],
    "B": [("c2", 1), ("c1", 2)],
    "C": [("c3", 1)],
}

ROLE_STAGE_ZIPS: dict[tuple[str, str], list[str]] = {
    ("A", "before"): [f"{GROUP_PREFIX}-state-{GROUP_ID}-c1.zip", f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c1.zip"],
    ("A", "after"): [f"{GROUP_PREFIX}-state-{GROUP_ID}-c1.zip", f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c1.zip"],
    ("B", "before"): [f"{GROUP_PREFIX}-state-{GROUP_ID}-c2.zip", f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c2.zip"],
    ("B", "after"): [f"{GROUP_PREFIX}-state-{GROUP_ID}-c2.zip", f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c2.zip"],
    ("B", "overlap"): [f"{GROUP_PREFIX}-state-{GROUP_ID}-c1-r2.zip", f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c1-r2.zip"],
    ("C", "before"): [f"{GROUP_PREFIX}-state-{GROUP_ID}-c3.zip", f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c3.zip"],
    ("C", "after"): [f"{GROUP_PREFIX}-state-{GROUP_ID}-c3.zip", f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c3.zip"],
}

ALL_BEFORE_AFTER_ZIPS = [
    f"{GROUP_PREFIX}-state-{GROUP_ID}-c1.zip",
    f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c1.zip",
    f"{GROUP_PREFIX}-state-{GROUP_ID}-c2.zip",
    f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c2.zip",
    f"{GROUP_PREFIX}-state-{GROUP_ID}-c3.zip",
    f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c3.zip",
]
ALL_OVERLAP_ZIPS = [
    f"{GROUP_PREFIX}-state-{GROUP_ID}-c1-r2.zip",
    f"{GROUP_PREFIX}-landmark-{GROUP_ID}-c1-r2.zip",
]
CLIP_ORDER = ["g01-c1", "g01-c1r", "g01-c2", "g01-c2r", "g01-c3", "g01-c3r"]
VALID_REVIEW_STATUSES = {"confirmed", "fixed", "false_positive", "unresolved"}

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
USER_TAG_RE = re.compile(r"(<(?:owner|assignee)\b[^>]*>)(.*?)(</(?:owner|assignee)>)", re.DOTALL)
PII_FIELD_RE = re.compile(r"(<(?:username|email|first_name|last_name)>)(.*?)(</(?:username|email|first_name|last_name)>)")
FORBIDDEN_MEDIA_EXTS = {".png", ".jpg", ".jpeg", ".mp4", ".avi", ".mov", ".mkv", ".bmp", ".webp"}


def run_dms(args: list[str], *, allow_blocker: bool = False) -> int:
    cmd = [sys.executable, "-m", "dms_lab", *args]
    print(f"\n>>> {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=REPO_ROOT)
    if proc.returncode == 0 or (allow_blocker and proc.returncode == 2):
        return proc.returncode
    raise SystemExit(f"Lenh that bai voi exit code {proc.returncode}: {' '.join(cmd)}")


def scrub_xml_pii(xml_text: str) -> str:
    def _clean_block(match: re.Match[str]) -> str:
        head, body, tail = match.groups()
        cleaned_body = PII_FIELD_RE.sub(r"\1\3", body)
        return f"{head}{cleaned_body}{tail}"

    cleaned = USER_TAG_RE.sub(_clean_block, xml_text)
    emails = EMAIL_RE.findall(cleaned)
    if emails:
        raise ValueError(f"Phat hien email con sot trong XML sau khi lam sach: {emails[:3]}")
    return cleaned


def sanitize_zip_to(src_zip: Path, dst_zip: Path) -> None:
    """Read raw CVAT zip without modifying it and write a PII-clean annotations-only zip to dst_zip."""
    from dms_lab.cvat_adapter import load_exports

    if not src_zip.exists():
        raise FileNotFoundError(f"Khong tim thay file ZIP: {src_zip}")
    if src_zip.resolve() == dst_zip.resolve():
        raise ValueError("Khong ghi de truc tiep file raw export; src_zip va dst_zip phai khac nhau.")

    dst_zip.parent.mkdir(parents=True, exist_ok=True)
    xml_count = 0
    with zipfile.ZipFile(src_zip, "r") as zin, zipfile.ZipFile(dst_zip, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            if info.is_dir():
                continue
            ext = Path(info.filename).suffix.lower()
            if ext in FORBIDDEN_MEDIA_EXTS:
                dst_zip.unlink(missing_ok=True)
                raise ValueError(
                    f"NGUY HIEM: {src_zip.name} chua file media '{info.filename}'! "
                    "Hay export annotations-only (tat 'Save images' tren CVAT)."
                )
            data = zin.read(info.filename)
            if ext == ".xml":
                xml_count += 1
                text = data.decode("utf-8")
                clean_text = scrub_xml_pii(text)
                clean_info = zipfile.ZipInfo(filename=info.filename, date_time=(2026, 1, 1, 0, 0, 0))
                clean_info.compress_type = zipfile.ZIP_DEFLATED
                zout.writestr(clean_info, clean_text.encode("utf-8"))

    if xml_count == 0:
        dst_zip.unlink(missing_ok=True)
        raise ValueError(f"{src_zip.name} khong chua file XML nao.")

    parsed = load_exports(dst_zip)
    if not parsed:
        raise ValueError(f"Khong doc duoc CVAT export sau khi lam sach: {dst_zip}")


def verify_clean_zip(zip_path: Path) -> None:
    from dms_lab.cvat_adapter import load_exports

    if not zip_path.exists():
        raise FileNotFoundError(f"Thieu file ZIP bat buoc: {zip_path}")
    with zipfile.ZipFile(zip_path, "r") as zf:
        xml_seen = 0
        for info in zf.infolist():
            if info.is_dir():
                continue
            ext = Path(info.filename).suffix.lower()
            if ext in FORBIDDEN_MEDIA_EXTS:
                raise ValueError(f"ZIP {zip_path} chua file anh/video bi cam: {info.filename}")
            if ext == ".xml":
                xml_seen += 1
                txt = zf.read(info.filename).decode("utf-8")
                if EMAIL_RE.search(txt):
                    raise ValueError(f"ZIP {zip_path} van con dia chi email ca nhan trong {info.filename}!")
                for m in USER_TAG_RE.finditer(txt):
                    for fm in PII_FIELD_RE.finditer(m.group(2)):
                        if fm.group(2).strip():
                            raise ValueError(
                                f"ZIP {zip_path} van con thong tin <owner>/<assignee> chua xoa trong {info.filename}!"
                            )
        if xml_seen == 0:
            raise ValueError(f"ZIP {zip_path} khong co annotations.xml")
    load_exports(zip_path)


def _sync_member_review_csv(role: str, issues_csv: Path) -> Path:
    """Populate team_parts/review_<role>.csv with own-clip flags from before check while keeping prior edits."""
    from dms_lab.report import ISSUE_COLS

    rev_path = REPO_ROOT / "team_parts" / f"review_{role}.csv"
    rev_path.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, dict[str, str]] = {}
    if rev_path.exists():
        for r in csv.DictReader(rev_path.open(encoding="utf-8")):
            if r.get("issue_id"):
                existing[r["issue_id"]] = r

    own_clips = ROLE_OWN_CLIPS[role]
    reviewer_tag = ROLE_REVIEWER[role]
    merged: list[dict[str, str]] = []
    seen_ids: set[str] = set()

    if issues_csv.exists():
        for r in csv.DictReader(issues_csv.open(encoding="utf-8")):
            if r.get("clip_id") not in own_clips:
                continue
            if r.get("rule_id") == "EXPORT_COVERAGE":
                continue
            iid = r["issue_id"]
            seen_ids.add(iid)
            old = existing.get(iid, {})
            row = dict(r)
            row["reviewer"] = old.get("reviewer") or reviewer_tag
            if old.get("status") and old["status"] != "open":
                row["status"] = old["status"]
            if old.get("decision"):
                row["decision"] = old["decision"]
            if old.get("evidence_ref"):
                row["evidence_ref"] = old["evidence_ref"]
            merged.append(row)

    # Preserve any previously reviewed rows even if before was re-exported
    for iid, old in existing.items():
        if iid not in seen_ids and old.get("status", "").strip() in VALID_REVIEW_STATUSES:
            merged.append(old)

    with rev_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ISSUE_COLS)
        w.writeheader()
        w.writerows(merged)
    return rev_path


def cmd_tasks(a: argparse.Namespace) -> int:
    run_dms(["preflight", "--config", "config/lab.yaml", "--cvat", "on"])
    for clip, rep in ROLE_CLIPS[a.role]:
        cmd = ["create-tasks", "--clips", clip]
        if rep > 1:
            cmd.extend(["--replica", str(rep)])
        if a.apply:
            cmd.append("--apply")
        run_dms(cmd)
    if not a.apply:
        print("\n[DRY-RUN] Chua ghi len CVAT. Neu danh sach task dung, chay lai voi co --apply.")
    else:
        print(f"\n[OK] Da tao/kiem tra xong task cho thanh vien {a.role} ({ROLE_REVIEWER[a.role]}). Mo http://localhost:8080 de gan nhan.")
    return 0


def cmd_pack(a: argparse.Namespace) -> int:
    key = (a.role, a.stage)
    if key not in ROLE_STAGE_ZIPS:
        if a.stage == "overlap":
            raise SystemExit("Chi thanh vien B moi co nhiem vu xuat ban overlap (--role B --stage overlap).")
        raise SystemExit(f"To hop khong hop le: role={a.role}, stage={a.stage}")

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    raw_dir = REPO_ROOT / "exports" / f"raw_{a.role.lower()}_{a.stage}_{ts}"
    replica = 2 if a.stage == "overlap" else 1

    export_cmd = ["export", "--out", str(raw_dir)]
    if replica == 2:
        export_cmd.extend(["--replica", "2"])
    run_dms(export_cmd)

    dst_stage_dir = REPO_ROOT / "submission" / "exports" / a.stage
    self_zip_dir = REPO_ROOT / "exports" / f"clean_{a.role.lower()}_{a.stage}_{ts}"
    self_zip_dir.mkdir(parents=True, exist_ok=True)

    wanted = ROLE_STAGE_ZIPS[key]
    for zname in wanted:
        src = raw_dir / zname
        if not src.exists():
            raise SystemExit(
                f"Khong tim thay {src}. Hay kiem tra ban da chay 'tasks --role {a.role} --apply' tren CVAT nay chua."
            )
        dst = dst_stage_dir / zname
        sanitize_zip_to(src, dst)
        shutil.copy2(dst, self_zip_dir / zname)
        print(f"[CLEAN] Da xuat & xoa PII: {dst.relative_to(REPO_ROOT)}")

    work_self = REPO_ROOT / "work" / f"self_{a.role.lower()}_{a.stage}"
    rep_self = REPO_ROOT / "reports" / f"self_{a.role.lower()}_{a.stage}"
    if work_self.exists():
        shutil.rmtree(work_self)
    if rep_self.exists():
        shutil.rmtree(rep_self)

    run_dms(["normalize", "--input", str(self_zip_dir), "--out", str(work_self)], allow_blocker=True)
    rc = run_dms(["check", "--input", str(work_self), "--out", str(rep_self)], allow_blocker=True)

    print(f"\n[BAO CAO CUC BO] Mo bang trinh duyet (link mo thang CVAT may ban): {rep_self / 'report.html'}")
    if a.stage == "before":
        rev_path = _sync_member_review_csv(a.role, rep_self / "issues.csv")
        print(f"[QC CA NHAN - BUOC TIEP THEO]:")
        print(f"  1. Xem cac co trong {rep_self / 'report.html'}")
        print(f"  2. Mo {rev_path.relative_to(REPO_ROOT)} dien status (fixed/confirmed/false_positive/unresolved), decision va evidence_ref")
        print(f"  3. Sua cac loi that tren CVAT -> Save -> chay: python scripts/team_workflow.py pack --role {a.role} --stage after")
    elif a.stage == "after":
        if rc == 2:
            print("[CANH BAO] Ban AFTER cua ban van con BLOCKER! Hay xem report.html va sua triet de tren CVAT.")
        print(f"[QC CA NHAN - HOAN TAT]:")
        print(f"  - Dien phieu QC cua ban tai: team_parts/qc_form_{a.role}.csv va ghi chu tai: team_parts/notes_{a.role}.md")
        print(f"  - Kiem tra truoc khi push: python scripts/team_workflow.py check-member --role {a.role}")
    return 0


def cmd_check_member(a: argparse.Namespace) -> int:
    role = a.role
    problems: list[str] = []

    stages = ["before", "after"] + (["overlap"] if role == "B" else [])
    for st in stages:
        for zname in ROLE_STAGE_ZIPS[(role, st)]:
            zp = REPO_ROOT / "submission" / "exports" / st / zname
            try:
                verify_clean_zip(zp)
            except Exception as e:
                problems.append(f"[{st}] {e}")

    rev_p = REPO_ROOT / "team_parts" / f"review_{role}.csv"
    if not rev_p.exists():
        problems.append(f"Thieu {rev_p.relative_to(REPO_ROOT)}")
    else:
        rrows = list(csv.DictReader(rev_p.open(encoding="utf-8")))
        good = [
            r for r in rrows
            if r.get("status", "").strip() in VALID_REVIEW_STATUSES
            and r.get("decision", "").strip()
            and r.get("evidence_ref", "").strip()
        ]
        if rrows and len(good) == 0:
            problems.append(
                f"team_parts/review_{role}.csv co {len(rrows)} flag nhung chua dong nao dien du status + decision + evidence_ref (can it nhat 1-2 dong)."
            )
        elif not rrows:
            print(f"[Luu y] team_parts/review_{role}.csv khong co flag nao tu luot before (dam bao ca nhom A+B+C cong lai co >= 3 flag da review).")

    form_p = REPO_ROOT / "team_parts" / f"qc_form_{role}.csv"
    if not form_p.exists():
        problems.append(f"Thieu {form_p.relative_to(REPO_ROOT)}")
    else:
        frows = list(csv.DictReader(form_p.open(encoding="utf-8")))
        unfilled = [r for r in frows if r.get("result", "").strip() not in {"pass", "fail", "n/a"}]
        if unfilled:
            problems.append(f"team_parts/qc_form_{role}.csv con {len(unfilled)}/{len(frows)} dong chua dien result (pass/fail/n/a).")

    if problems:
        print(f"\n[CHUA XONG] Thanh vien {role} ({ROLE_REVIEWER[role]}) can xu ly {len(problems)} muc truoc khi push:")
        for i, p in enumerate(problems, 1):
            print(f"  {i}. {p}")
        return 2

    print(f"\n[PASS] Phan viec & QC ca nhan cua Thanh vien {role} ({ROLE_REVIEWER[role]}) da DU va SACH PII!")
    add_paths = "submission/exports/before submission/exports/after team_parts"
    if role == "B":
        add_paths = "submission/exports/before submission/exports/after submission/exports/overlap team_parts"
    ROLE_BRANCH = {"A": "cao-thi-thuy-hien", "B": "nguyen-khoa-minh", "C": "vu-thi-nhung"}
    print(f"Chay lenh sau de day len Git:\n  git add {add_paths}\n  git commit -m \"member {role}: complete labels and self-QC\"\n  git push -u origin {ROLE_BRANCH[role]}")
    return 0


def cmd_sanitize_dir(a: argparse.Namespace) -> int:
    target = (REPO_ROOT / a.dir).resolve()
    if not target.exists():
        raise SystemExit(f"Khong tim thay thu muc: {target}")
    zips = sorted(target.glob("*.zip"))
    if not zips:
        print(f"Khong co file .zip nao trong {target}")
        return 0
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup = REPO_ROOT / "exports" / f"backup_before_sanitize_{ts}"
    backup.mkdir(parents=True, exist_ok=True)
    for zp in zips:
        raw_copy = backup / zp.name
        shutil.copy2(zp, raw_copy)
        sanitize_zip_to(raw_copy, zp)
        print(f"[CLEAN] {zp.relative_to(REPO_ROOT)} (raw backup -> {raw_copy.relative_to(REPO_ROOT)})")
    return 0


def _merge_team_qc_artifacts(before_issues_csv: Path) -> list[dict[str, str]]:
    """Combine team_parts/review_{A,B,C}.csv -> submission/qc/review_log.csv and qc_form_{A,B,C}.csv -> submission/qc/qc_form.csv."""
    from dms_lab.qc import QC_FORM_COLS
    from dms_lab.report import ISSUE_COLS

    by_id: dict[str, dict[str, str]] = {}
    ordered_ids: list[str] = []

    for role in ("A", "B", "C"):
        rp = REPO_ROOT / "team_parts" / f"review_{role}.csv"
        if rp.exists():
            for r in csv.DictReader(rp.open(encoding="utf-8")):
                iid = r.get("issue_id", "").strip()
                if not iid:
                    continue
                if iid not in by_id:
                    ordered_ids.append(iid)
                    by_id[iid] = r
                elif r.get("status", "").strip() in VALID_REVIEW_STATUSES:
                    by_id[iid] = r

    if before_issues_csv.exists():
        for r in csv.DictReader(before_issues_csv.open(encoding="utf-8")):
            iid = r.get("issue_id", "").strip()
            if iid and iid not in by_id:
                ordered_ids.append(iid)
                by_id[iid] = r

    merged_reviews = [by_id[i] for i in ordered_ids]
    # Put reviewed items at the top for readability
    merged_reviews.sort(key=lambda r: (0 if r.get("status", "").strip() in VALID_REVIEW_STATUSES else 1, r.get("clip_id", ""), r.get("issue_id", "")))
    out_rev = REPO_ROOT / "submission" / "qc" / "review_log.csv"
    out_rev.parent.mkdir(parents=True, exist_ok=True)
    with out_rev.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=ISSUE_COLS)
        w.writeheader()
        w.writerows(merged_reviews)
    print(f"[MERGE] Da gop review_A/B/C.csv -> {out_rev.relative_to(REPO_ROOT)} ({len(merged_reviews)} dong)")

    form_rows: list[dict[str, str]] = []
    for role in ("A", "B", "C"):
        fp = REPO_ROOT / "team_parts" / f"qc_form_{role}.csv"
        if fp.exists():
            form_rows.extend(csv.DictReader(fp.open(encoding="utf-8")))
    if form_rows:
        clip_rank = {c: idx for idx, c in enumerate(CLIP_ORDER)}
        form_rows.sort(key=lambda r: (clip_rank.get(r.get("clip_id", ""), 99), r.get("item_id", "")))
        out_form = REPO_ROOT / "submission" / "qc" / "qc_form.csv"
        today = date.today().isoformat()
        for r in form_rows:
            if not r.get("reviewed_at", "").strip():
                r["reviewed_at"] = today
        with out_form.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=QC_FORM_COLS)
            w.writeheader()
            w.writerows(form_rows)
        print(f"[MERGE] Da gop qc_form_A/B/C.csv -> {out_form.relative_to(REPO_ROOT)} ({len(form_rows)} dong)")

    return merged_reviews


def _layer_of_rule(rule_id: str, point_id: str) -> str:
    if rule_id.startswith("EVENT_"):
        return "B_events"
    if point_id != "" or rule_id in {"DUPLICATE_POINT_ID", "MISSING_POINT_ID", "INVALID_COORD", "BAD_GROUP", "OUT_OF_FRAME_VISIBLE", "OUTSIDE_REASON", "VISIBILITY_MIN"}:
        return "A_landmark_points"
    return "A_state_frames"


def _write_qc_yamls_and_run_summary(before_norm: Path, after_norm: Path, reviews: list[dict[str, str]]) -> None:
    def _counts(norm_dir: Path) -> tuple[int, int, int]:
        st = norm_dir / "states.csv"
        lm = norm_dir / "landmarks.csv"
        ev = norm_dir / "events.csv"
        n_st = sum(1 for _ in csv.DictReader(st.open(encoding="utf-8"))) if st.exists() else 1440
        n_lm = sum(1 for _ in csv.DictReader(lm.open(encoding="utf-8"))) if lm.exists() else 600
        n_ev = sum(1 for _ in csv.DictReader(ev.open(encoding="utf-8"))) if ev.exists() else 1
        return max(n_st, 1), max(n_lm, 1), max(n_ev, 1)

    err_before = {"A_state_frames": 0, "A_landmark_points": 0, "B_events": 0}
    err_after = {"A_state_frames": 0, "A_landmark_points": 0, "B_events": 0}
    crit_unres = 0

    for r in reviews:
        st = r.get("status", "").strip()
        lay = _layer_of_rule(r.get("rule_id", ""), str(r.get("point_id", "")).strip())
        if st in {"confirmed", "fixed"}:
            err_before[lay] += 1
        if st == "confirmed":
            err_after[lay] += 1
        if st == "unresolved" and r.get("severity") in {"blocker", "error"}:
            crit_unres += 1

    yb = REPO_ROOT / "qc" / "qc_input_before.yaml"
    ya = REPO_ROOT / "qc" / "qc_input_after.yaml"
    yb.parent.mkdir(parents=True, exist_ok=True)

    if not yb.exists():
        n_st, n_lm, n_ev = _counts(before_norm)
        yb.write_text(
            "# Tu dong uoc tinh tu review_log.csv (chinh lai neu can truoc khi chot)\n"
            "layers:\n"
            f"  - {{name: A_state_frames, sample_n: {n_st}, confirmed_errors: {err_before['A_state_frames']}}}\n"
            f"  - {{name: A_landmark_points, sample_n: {n_lm}, confirmed_errors: {err_before['A_landmark_points']}}}\n"
            f"  - {{name: B_events, sample_n: {n_ev}, confirmed_errors: {err_before['B_events']}, critical_unresolved: 0}}\n"
            "permission_ok: true\n"
            "reference_ok: true\n"
            "review_complete: true\n",
            encoding="utf-8",
        )
        print(f"[QC] Da tao {yb.relative_to(REPO_ROOT)}")

    if not ya.exists():
        n_st, n_lm, n_ev = _counts(after_norm)
        ya.write_text(
            "# Tu dong uoc tinh tu review_log.csv sau khi sua tren CVAT (chinh lai neu can truoc khi chot)\n"
            "layers:\n"
            f"  - {{name: A_state_frames, sample_n: {n_st}, confirmed_errors: {err_after['A_state_frames']}}}\n"
            f"  - {{name: A_landmark_points, sample_n: {n_lm}, confirmed_errors: {err_after['A_landmark_points']}}}\n"
            f"  - {{name: B_events, sample_n: {n_ev}, confirmed_errors: {err_after['B_events']}, critical_unresolved: {crit_unres}}}\n"
            "permission_ok: true\n"
            "reference_ok: true\n"
            "review_complete: true\n",
            encoding="utf-8",
        )
        print(f"[QC] Da tao {ya.relative_to(REPO_ROOT)}")

    run_dms(["qc", "--input", str(ya), "--before", str(yb), "--out", "submission/qc/qc_summary.json"])


def cmd_finalize(_a: argparse.Namespace) -> int:
    before_dir = REPO_ROOT / "submission" / "exports" / "before"
    after_dir = REPO_ROOT / "submission" / "exports" / "after"
    overlap_dir = REPO_ROOT / "submission" / "exports" / "overlap"
    norm_after = REPO_ROOT / "submission" / "normalized"

    for zname in ALL_BEFORE_AFTER_ZIPS:
        verify_clean_zip(before_dir / zname)
        verify_clean_zip(after_dir / zname)
    for zname in ALL_OVERLAP_ZIPS:
        verify_clean_zip(overlap_dir / zname)

    for gk in (
        before_dir / ".gitkeep",
        after_dir / ".gitkeep",
        overlap_dir / ".gitkeep",
        norm_after / ".gitkeep",
    ):
        gk.unlink(missing_ok=True)

    for d in (REPO_ROOT / "work" / "before", REPO_ROOT / "work" / "overlap", norm_after,
              REPO_ROOT / "submission" / "qc" / "before", REPO_ROOT / "submission" / "qc" / "after"):
        if d.exists():
            shutil.rmtree(d)

    run_dms(
        ["normalize", "--input", "submission/exports/before", "--out", "work/before", "--manifest", "submission/manifest"],
        allow_blocker=True,
    )
    norm_rep_b = REPO_ROOT / "work" / "before" / "normalization_report.json"
    if norm_rep_b.exists():
        ne = json.loads(norm_rep_b.read_text(encoding="utf-8")).get("not_exported", {})
        if ne.get("clips") or ne.get("images"):
            raise SystemExit(f"LOI: Ban gop before van thieu clip/anh: {ne}")

    run_dms(["check", "--input", "work/before", "--out", "submission/qc/before"], allow_blocker=True)

    rc_norm_after = run_dms(
        ["normalize", "--input", "submission/exports/after", "--out", "submission/normalized", "--manifest", "submission/manifest"],
        allow_blocker=True,
    )
    rc_chk_after = run_dms(["check", "--input", "submission/normalized", "--out", "submission/qc/after"], allow_blocker=True)

    run_dms(
        ["normalize", "--input", "submission/exports/overlap", "--out", "work/overlap", "--manifest", "submission/manifest"],
        allow_blocker=True,
    )
    run_dms(
        ["compare", "--ref", "submission/normalized", "--pred", "work/overlap", "--intersect", "--out", "submission/qc/agreement.json"]
    )

    reviews = _merge_team_qc_artifacts(REPO_ROOT / "submission" / "qc" / "before" / "issues.csv")
    _write_qc_yamls_and_run_summary(REPO_ROOT / "work" / "before", norm_after, reviews)

    print("\n=== KIEM TRA SAN SANG NOP BAI (AUDIT) ===")
    warnings: list[str] = []
    if rc_norm_after != 0 or rc_chk_after != 0:
        warnings.append("submission/qc/after van con BLOCKER (exit code 2) — hay sua tren CVAT truoc khi Release!")

    rev_log = REPO_ROOT / "submission" / "qc" / "review_log.csv"
    rows = list(csv.DictReader(rev_log.open(encoding="utf-8"))) if rev_log.exists() else []
    good = [
        r for r in rows
        if r.get("status", "").strip() in VALID_REVIEW_STATUSES
        and r.get("decision", "").strip()
        and r.get("evidence_ref", "").strip()
    ]
    if len(good) < 3:
        warnings.append(f"submission/qc/review_log.csv moi co {len(good)} dong du status + decision + evidence_ref (can >= 3).")

    qc_form = REPO_ROOT / "submission" / "qc" / "qc_form.csv"
    if qc_form.exists():
        frows = list(csv.DictReader(qc_form.open(encoding="utf-8")))
        unfilled = [r for r in frows if r.get("result", "").strip() not in {"pass", "fail", "n/a"}]
        if unfilled:
            warnings.append(f"submission/qc/qc_form.csv con {len(unfilled)}/{len(frows)} dong chua dien cot result (pass/fail/n/a).")
    else:
        warnings.append("Thieu submission/qc/qc_form.csv")

    for doc_name in ("README.md", "report.md"):
        p = REPO_ROOT / "submission" / doc_name
        if not p.exists():
            warnings.append(f"Thieu submission/{doc_name}")
        elif "TODO" in p.read_text(encoding="utf-8"):
            warnings.append(f"submission/{doc_name} van con chu 'TODO' chua dien het.")

    for media in (REPO_ROOT / "submission").rglob("*"):
        if media.is_file() and media.suffix.lower() in FORBIDDEN_MEDIA_EXTS:
            warnings.append(f"NGUY HIEM: Co file media trong submission/: {media.relative_to(REPO_ROOT)}")

    if warnings:
        print("Cac muc can hoan tat truoc khi gan tag day21-submission:")
        for i, w in enumerate(warnings, 1):
            print(f"  {i}. {w}")
    else:
        print("[PASS] Tat ca tep trong submission/ da du, sach PII va khong con TODO!")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Day 21 group g01 Git collaboration helper (self-QC per job)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("tasks", help="Check preflight & create CVAT tasks for role A, B, or C (dry-run by default)")
    sp.add_argument("--role", required=True, choices=["A", "B", "C"])
    sp.add_argument("--apply", action="store_true", help="Actually create tasks on local CVAT")
    sp.set_defaults(fn=cmd_tasks)

    sp = sub.add_parser("pack", help="Export from CVAT, strip PII, copy to submission/exports/<stage>, and self-check")
    sp.add_argument("--role", required=True, choices=["A", "B", "C"])
    sp.add_argument("--stage", required=True, choices=["before", "after", "overlap"])
    sp.set_defaults(fn=cmd_pack)

    sp = sub.add_parser("check-member", help="Verify this member finished exports + review_<role>.csv + qc_form_<role>.csv before push")
    sp.add_argument("--role", required=True, choices=["A", "B", "C"])
    sp.set_defaults(fn=cmd_check_member)

    sp = sub.add_parser("sanitize-dir", help="Sanitize & verify existing ZIP files in a folder (backs up raw first)")
    sp.add_argument("--dir", required=True, help="Relative folder path, e.g. submission/exports/before")
    sp.set_defaults(fn=cmd_sanitize_dir)

    sp = sub.add_parser("finalize", help="Merge all 3 members' exports & QC files, run compare + qc, and audit submission/")
    sp.set_defaults(fn=cmd_finalize)

    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
