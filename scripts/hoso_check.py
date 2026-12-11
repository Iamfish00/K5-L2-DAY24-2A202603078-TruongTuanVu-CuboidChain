"""Kiem tra NOI DUNG ho so Day 24: so lieu that da nam trong tep chua, hay moi la tieu de trong.

`python -m labkit` chi soat hinh thuc (tep ton tai, dung cot, dung ten) nen bo ho so chi co
tieu de + dat tiu present.pdf gia van bao "Du cau truc ho so". Lenh nay doi nguoc: dem dong,
dem o trong, doi chieu frame/ID/nguoi voi lich, va khap khi con bat ky hang muc trong.

    python scripts/hoso_check.py                     # moc submit
    python scripts/hoso_check.py --checkpoint round-1
    python scripts/hoso_check.py --json

Ket qua in bang 3 trang thai:
  DA CO   - co dong du lieu va qua kiem tra noi dung
  TRONG   - tep ton tai nhung chua co dong/o can dien
  THIEU   - khong co tep
  LECH    - co du lieu nhung trai voi lich/ma loi/quy uoc (khong the coi la xong)
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

def _repo_root() -> Path:
    """Tim goc repo gan nhat co ca ket-qua/ va scripts/ (de chay duoc tu local/dung-cu)."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "ket-qua").is_dir() and (parent / "scripts").is_dir():
            return parent
    return Path(__file__).resolve().parents[1]

ROOT = _repo_root()
CLASSES = {"Car", "Truck", "Bus", "Cyclist", "Pedestrian"}
CODES = {f"E{i}" for i in range(1, 10)}
MUCS = {"nang", "chinh", "nhe"}
SOURCES = {"T", "K1", "PL"}
STAGES = ("T", "K1", "K2")
CHECKS = ("round-1", "qc", "submit")
NULL_OK = {"null", "-", "—", "0/0"}
PLACEHOLDER = re.compile(r"<[^>\n]+>|\bTODO\b|\bTBD\b|\bđiền\b|chưa đo|chưa điền|<id>")
EMPTY_CELL = re.compile(r"^\s*$")


def rows_of(path: Path) -> list[dict] | None:
    if not path.is_file():
        return None
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return [{k: (v or "").strip() for k, v in row.items() if k} for row in csv.DictReader(handle)]


def schedule_of(folder: Path) -> dict[str, dict]:
    rows = rows_of(folder / "schedule.csv") or []
    out = {}
    for row in rows:
        out[row["lat"]] = {"frames": row.get("frames", "").split(),
                           "people": {row.get(k, "") for k in ("T", "K1", "K2")} - {""}}
    return out


def snap_name(round_number: str, part: str, stage: str) -> str:
    return f"snapshots/r0_{part}.csv" if round_number == "0" else f"snapshots/r{round_number}_{part}_{stage}.csv"


def check_snapshot(folder: Path, name: str, spec: dict, results: list) -> None:
    rows = rows_of(folder / name)
    if rows is None:
        results.append((name, "THIEU", "chưa xuất từ CVAT"))
        return
    frames = {f for f in spec["frames"]} if spec else set()
    bad_frame = sorted({r["frame"] for r in rows} - frames) if frames else []
    bad_class = sorted({r["class"] for r in rows} - CLASSES)
    bad_occ = sorted({r.get("occluded", "") for r in rows} - {"0", "1"})
    dup_id = [k for k, n in Counter((r["frame"], r["id"]) for r in rows).items() if n > 1]
    far = [r for r in rows if math.hypot(float(r["x"]), float(r["y"])) > 50.5]
    problems = []
    if not rows:
        results.append((name, "TRONG", "tiêu đề, 0 hộp"))
        return
    if bad_frame:
        problems.append(f"frame ngoài lịch {bad_frame[:3]}")
    if bad_class:
        problems.append(f"lớp lạ {bad_class}")
    if bad_occ:
        problems.append(f"occluded lạ {bad_occ}")
    if dup_id:
        problems.append(f"ID trùng {dup_id[:3]}")
    if len({r["frame"] for r in rows}) < len(frames) and frames:
        problems.append(f"chỉ {len({r['frame'] for r in rows})}/{len(frames)} frame có hộp")
    if far:
        problems.append(f"{len(far)} hộp ngoài 50 m")
    status = "LECH" if problems else "DA CO"
    results.append((name, status, "; ".join(problems) or f"{len(rows)} hộp, {len({r['frame'] for r in rows})} frame"))


def check_audit(folder: Path, name: str, spec: dict, results: list) -> None:
    rows = rows_of(folder / name)
    if rows is None:
        results.append((name, "THIEU", "chưa có nhật ký"))
        return
    if not rows:
        results.append((name, "TRONG", "mới có tiêu đề, chưa ghi lỗi nào"))
        return
    need: list[str] = []
    missing_code = [i for i, r in enumerate(rows, 2) if r.get("ma_loi") not in CODES]
    bad_muc = sum(1 for r in rows if r.get("muc") and r["muc"] not in MUCS)
    bad_src = sum(1 for r in rows if r.get("nguon_loi") and r["nguon_loi"] not in SOURCES)
    no_proof = sum(1 for r in rows if not r.get("ghi_chu"))
    bad_luot = sum(1 for r in rows if r.get("luot") not in {"2", "3"})
    bad_role = sum(1 for r in rows if r.get("tac_gia") and r.get("tac_gia") == r.get("nguoi_kiem"))
    bad_frame = [r for r in rows if r.get("frame") not in set(spec.get(r.get("lat", ""), {}).get("frames", []))]
    ids_outside = []
    for r in rows:
        if not r.get("box_id") or r.get("luot") not in {"2", "3"}:
            continue
        snapshot = spec.get(r.get("lat")) and rows_of(folder / snap_name(r.get("round", "1"), r["lat"],
                                                                       {"2": "T", "3": "K1"}[r["luot"]]))
        if snapshot is None:
            continue
        if r["box_id"] not in {s["id"] for s in snapshot if s["frame"] == r["frame"]}:
            ids_outside.append((r["frame"], r["box_id"]))
    round_value = sorted({r.get("round", "") for r in rows} - {""})
    if missing_code:
        need.append(f"{len(missing_code)} dòng thiếu/sai ma_loi (dòng {missing_code[:3]})")
    for label, count in (("muc sai", bad_muc), ("nguon_loi sai", bad_src), ("luot sai", bad_luot),
                         ("thiếu bằng chứng ở ghi_chu", no_proof), ("tác giả = người kiểm", bad_role),
                         ("frame không thuộc phần việc", len(bad_frame))):
        if count:
            need.append(f"{count} dòng {label}")
    if ids_outside:
        need.append(f"{len(ids_outside)} box_id không có trong snapshot lượt đó (vd {ids_outside[:2]})")
    rate = 1 - len(missing_code) / len(rows)
    if rate < 0.9:
        need.append("tỷ lệ dòng có mã lỗi < 90% theo rubric")
    covered = {r.get("lat") for r in rows if r.get("lat")}
    infos = []
    if len(covered) < len(spec):
        infos.append("chưa có dòng cho " + ", ".join(sorted(set(spec) - covered))
                     + " (phần việc sạch lỗi thì để trống, đừng bịa dòng)")
    status = "LECH" if need else "DA CO"
    detail = "; ".join(need + infos) or f"{len(rows)} dòng, mã {round_value or ['?']}"
    if "round-2" in name or name.endswith("_r2.csv"):
        codes = {r.get("co_bi_script_co") for r in rows}
        if codes <= {"", None}:
            status = "LECH"
            detail += "; thiếu cột co_bi_script_co (vòng 2 bắt buộc)"
    results.append((name, status, detail))


def check_qc5(folder: Path, spec: dict, results: list) -> None:
    rows = rows_of(folder / "qc5.csv")
    if rows is None:
        results.append(("qc5.csv", "THIEU", "chưa rút mẫu"))
        return
    if not rows:
        results.append(("qc5.csv", "TRONG", "mới có tiêu đề, chưa kiểm hộp nào"))
        return
    per = Counter(r["lat"] for r in rows)
    unique = {(r["frame"], r["box_id"]) for r in rows}
    empty = [c for c in ("dung_sai", "ma_loi", "muc", "rule_id")
             if sum(1 for r in rows if not r.get(c)) > len(rows) * 0.5]
    bad_verdict = sorted({r["dung_sai"] for r in rows if r.get("dung_sai")} - {"dung", "sai"})
    bad_pending = sorted({r["ambiguous_pending"] for r in rows if r.get("ambiguous_pending")} - {"yes", "no"})
    notes = [f"{len(rows)} dòng, {len(unique)} hộp"]
    status = "DA CO"
    if len(unique) < 60:
        status = "LECH" if unique else "TRONG"
        notes.append(f"mẫu {len(unique)} < 60")
    if per and min(per.get(p, 0) for p in spec) < 10:
        status, notes = "LECH", notes + [f"hạn ngạch/part: {dict(per)}"]
    if empty:
        status, notes = "LECH", notes + [f"trên 50% dòng trống cột {empty}"]
    if bad_verdict:
        status, notes = "LECH", notes + [f"giá trị dung_sai lạ {bad_verdict}"]
    if bad_pending:
        status, notes = "LECH", notes + [f"ambiguous_pending lạ {bad_pending}"]
    results.append(("qc5.csv", status, "; ".join(notes)))

    frames = rows_of(folder / "qc5-frames.csv")
    if frames is None:
        results.append(("qc5-frames.csv", "THIEU", "chưa quét frame"))
    elif not frames:
        results.append(("qc5-frames.csv", "TRONG", "chưa ghi lượt quét nào"))
    else:
        covered = {r["lat"] for r in frames}
        status = "DA CO" if covered >= set(spec) else "LECH"
        results.append(("qc5-frames.csv", status,
                        f"{len(frames)} dòng · phủ {len(covered)}/{len(spec)} phần việc"))


def check_cr_form(folder: Path, results: list) -> None:
    rows = rows_of(folder / "cr_form.csv")
    if rows is None:
        results.append(("cr_form.csv", "THIEU", "chưa gửi đề xuất"))
        return
    if not rows:
        results.append(("cr_form.csv", "TRONG",
                        "mới có tiêu đề — rubric cần ≥ 3 đề xuất có bằng chứng"))
        return
    bad = [r["de_xuat_id"] for r in rows if r.get("trang_thai") not in {"da_duyet", "cho_duyet", "tu_choi"}]
    no_evidence = sum(1 for r in rows if not r.get("bang_chung") or not r.get("clip_frame"))
    approved = sum(1 for r in rows if r.get("trang_thai") == "da_duyet")
    notes = [f"{len(rows)} đề xuất, {approved} đã duyệt"]
    status = "DA CO" if not bad and not no_evidence else "LECH"
    if bad:
        notes.append(f"trang_thai lạ {bad}")
    if no_evidence:
        notes.append(f"{no_evidence} dòng thiếu clip_frame/bang_chung")
    if len(rows) < 3:
        status, notes = "LECH", notes + ["rubric cần ≥ 3 đề xuất"]
    results.append(("cr_form.csv", status, "; ".join(notes)))


def markdown_state(path: Path) -> tuple[str, str]:
    if not path.is_file() or path.stat().st_size == 0:
        return "THIEU", "không có tệp"
    text = path.read_text(encoding="utf-8-sig")
    hits = len(PLACEHOLDER.findall(text))
    empty_cells, tables, current = 0, [], None
    for line in text.splitlines():
        header = re.match(r"^##+\s+(.*)$", line)
        if header:
            current = header.group(1).strip()
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(set(c) <= set("-: ") for c in cells):
            continue
        blanks = sum(1 for c in cells[1:] if EMPTY_CELL.match(c))
        if blanks and (blanks + 1) == len(cells) and not current.startswith("Luật"):
            tables.append(current or "bảng")
        empty_cells += blanks
    notes = []
    if hits:
        notes.append(f"{hits} chỗ còn ô chờ (<…>, 'chưa đo', 'điền')")
    uniq_tables = sorted(set(tables), key=tables.index)
    if uniq_tables:
        notes.append("bảng chưa có số: " + ", ".join(f"'{t}'" for t in uniq_tables[:4]))
    return ("TRONG" if notes else "DA CO"), "; ".join(notes) or f"{len(text.splitlines())} dòng"


def check_pipeline(folder: Path, spec: dict, checkpoint: str, results: list) -> None:
    """Số liệu phái sinh: kiem tep chay lenh da duoc sinh ra chua."""
    wanted = {"round-1": ["snapshot_r0"],
              "qc": ["snapshot_r0", "script_eval_r1.json", "flags_eval_r1.csv", "audit_report_r1.json"],
              "submit": ["snapshot_r0", "script_eval_r1.json", "flags_eval_r1.csv", "audit_report_r1.json",
                         "script_eval_r2.json", "flags_eval_r2.csv", "audit_report_r2.json",
                         "script_report.md", "gold_report.md", "present.pdf"]}[checkpoint]
    for item in wanted:
        if item == "snapshot_r0":
            if not list((folder / "snapshots").glob("r0_L*.csv")):
                results.append(("snapshots/r0_L*.csv", "THIEU", "chưa có bản pre-label gốc"))
            continue
        path = folder / item
        if not path.is_file():
            results.append((item, "THIEU", "chưa chạy lệnh sinh tệp này"))
        elif item.endswith(".json"):
            try:
                doc = json.loads(path.read_text(encoding="utf-8"))
            except ValueError as exc:
                results.append((item, "LECH", f"JSON hỏng: {exc}"))
                continue
            keys = set(doc)
            missing = ({"recall", "precision_toi_thieu", "theo_luat"} - keys if "recall" in keys or keys
                       else keys)
            if item.startswith("audit_report"):
                empty = [k for k, v in doc.items() if isinstance(v, list) and not v]
                audit_rows = rows_of(folder / "audit_log_r1.csv") or rows_of(folder / "audit_log_r2.csv")
                sources = {r.get("nguon_loi") for r in (audit_rows or [])}
                why = ""
                if empty and sources and sources <= {"PL"}:
                    empty = [k for k in empty if k != "loi_tac_gia"]
                    why = "; `loi_tac_gia` rỗng là đúng vì mọi dòng đang mang nguon_loi=PL (chưa ai sửa)"
                status = "TRONG" if (not doc or empty) else "DA CO"
                results.append((item, status, f"{len(doc)} khoá" + (f"; rỗng: {empty}" if empty else "") + why))
            elif item.startswith("script_eval"):
                zero = doc.get("co") == 0 or not doc.get("snapshot_da_chay")
                results.append((item, "TRONG" if zero else "DA CO",
                                f"cờ={doc.get('co')} khớp={doc.get('khop')} recall={doc.get('recall')}"))
            else:
                results.append((item, "DA CO", f"{len(keys)} khoá"))
        elif path.stat().st_size < 400:
            results.append((item, "TRONG", f"{path.stat().st_size} byte, gần như trống"))
        else:
            results.append((item, "DA CO", f"{path.stat().st_size:,} byte"))
    checks_py = folder / "checks.py"
    if checks_py.is_file():
        n = len(re.findall(r"^def rule_", checks_py.read_text(encoding="utf-8-sig"), re.M))
        results.append(("checks.py", "DA CO" if n >= 6 else "LECH", f"{n} luật (rubric cần ≥ 6)"))
    else:
        results.append(("checks.py", "THIEU", "chưa có cổng QC"))


def check_submission(folder: Path, checkpoint: str) -> list[tuple[str, str, str]]:
    folder = folder if folder.is_absolute() else ROOT / folder
    spec = schedule_of(folder)
    results: list[tuple[str, str, str]] = []
    if not spec:
        return [("schedule.csv", "THIEU", "không đọc được lịch chuyền → mọi mục khác vô nghĩa")]

    parts = list(spec)
    for name in ("TEAM.md", "session.md", "guideline_v0.md"):
        status, note = markdown_state(folder / name)
        results.append((name, status, note))
    check_pipeline(folder, spec, checkpoint, results)
    for part in parts:
        check_snapshot(folder, f"snapshots/r0_{part}.csv", spec[part], results)
    if checkpoint in ("round-1", "submit"):
        for part in parts:
            for stage in STAGES:
                check_snapshot(folder, f"snapshots/r1_{part}_{stage}.csv", spec[part], results)
        check_audit(folder, "audit_log_r1.csv", spec, results)
    if checkpoint in ("qc", "submit"):
        status, note = markdown_state(folder / "guideline_v1.md")
        results.append(("guideline_v1.md", status, note))
        for part in parts:
            for stage in STAGES:
                check_snapshot(folder, f"snapshots/r2_{part}_{stage}.csv", spec[part], results)
        check_audit(folder, "audit_log_r2.csv", spec, results)
        check_cr_form(folder, results)
        check_qc5(folder, spec, results)
        for name in ("decision.md", "script_report.md", "member_report_v0.md"):
            status, note = markdown_state(folder / name)
            results.append((name, status, note))
    if checkpoint == "submit":
        for name in ("member_report_v1.md", "gold_report.md"):
            status, note = markdown_state(folder / name)
            results.append((name, status, note))
        pdf = folder / "present.pdf"
        if not pdf.is_file():
            results.append(("present.pdf", "THIEU", "chưa có 5 slide"))
        else:
            blob = pdf.read_bytes()
            pages = len(re.findall(rb"/Type\s*/Page[^s]", blob))
            ok = blob[:5] == b"%PDF-" and pages >= 5 and pdf.stat().st_size > 10_000
            results.append(("present.pdf", "DA CO" if ok else "TRONG",
                            f"đầu tệp {blob[:5]!r}, {pages} trang, {pdf.stat().st_size:,} byte"))
    return results


def second_round_swap(folder: Path, results: list) -> None:
    first, second = rows_of(folder / "schedule.csv"), rows_of(folder / "schedule_r2.csv")
    if second is None or not second:
        results.append(("schedule_r2.csv", "THIEU", "lịch vòng 2 chưa có → vòng 2 không chứng minh được đổi K1/K2"))
        return
    bad = [f"{b['lat']}" for a, b in zip(first, second)
           if (a["T"], a["frames"]) != (b["T"], b["frames"]) or (a["K1"], a["K2"]) != (b["K2"], b["K1"])]
    results.append(("schedule_r2.csv", "LECH" if bad else "DA CO",
                    f"{len(second)} phần việc" + (f"; không đổi đúng chỗ K1/K2 ở {bad}" if bad else "")))


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--checkpoint", choices=CHECKS, default="submit")
    parser.add_argument("--out-dir", type=Path, default=Path("ket-qua"))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    folder = args.out_dir if args.out_dir.is_absolute() else ROOT / args.out_dir
    results = check_submission(folder, args.checkpoint)
    if args.checkpoint in ("qc", "submit"):
        second_round_swap(folder, results)

    counts = Counter(status for _, status, _ in results)
    pending = [r for r in results if r[1] != "DA CO"]
    if args.json:
        print(json.dumps({"checkpoint": args.checkpoint, "counts": counts,
                          "hang_muc": [{"tep": t, "trang_thai": s, "chi_tiet": d} for t, s, d in results]},
                         ensure_ascii=False, indent=2))
    else:
        print(f"\n| Hạng mục | Trạng thái | Chi tiết |")
        print(f"| --- | --- | --- |")
        for name, status, detail in results:
            print(f"| {name} | {status} | {detail} |")
        print(f"\nMốc {args.checkpoint}: " + " · ".join(f"{k} {v}" for k, v in sorted(counts.items())))
        if pending:
            print(f"CHƯA XONG: {len(pending)}/{len(results)} hạng mục còn trống hoặc lệch."
                  " `labkit` chỉ soát hình thức — đừng báo đủ hồ sơ khi còn danh sách trên.")
        else:
            print(f"Đủ nội dung ở mốc {args.checkpoint}. Vẫn cần người đọc lại căn cứ trước khi ký.")
    return 1 if pending else 0


if __name__ == "__main__":
    raise SystemExit(main())
