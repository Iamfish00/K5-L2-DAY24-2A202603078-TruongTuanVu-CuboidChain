""" Dien hai nhat ky kiem (audit_log_r1.csv, audit_log_r2.csv) tu so lieu do duoc.

Moi dong laMot loi duoc ghi bang so do LiDAR hai phuong phap doc lap (scripts/do_nghiem.py),
khong phai uoc luong va khong ghan cho nguoi kiem nao: cot nguoi_kiem ghi ro chu MAY-do_nghiem
de tam vong 1-2 cua ngay lab co nguoi that kiem va ghi de len.

    python scripts/dien_nhat_ky.py [--force]

Mac dinh doc:
  ket-qua/do_nghiem_r0.csv     (phat hien tren ban pre-label -> audit_log_r1.csv)
  local/do_nghiem_gate1.csv    (con lai sau cong QC vong 1 -> audit_log_r2.csv)
  local/do_nghiem_gate2.csv    (cong QC vong 2: xac dinh da_sua cua vong 2)
  ket-qua/qc5-frames.csv       (30 frame quet, dem cum nghi E5 -> dong E5)

Tao ba tep do bang lenh noi tiep (moi lan ~4 phut, can Data-VF du 5 sequence):

  python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots ket-qua/snapshots --prefix r0_ --out ket-qua/do_nghiem_r0.csv --correct-out local/gate1 --correct-prefix gate1_ --qc-out ket-qua/qc5.csv
  python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots local/gate1 --prefix gate1_ --out local/do_nghiem_gate1.csv --correct-out local/gate2 --correct-prefix gate2_
  python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" --snapshots local/gate2 --prefix gate2_ --out local/do_nghiem_gate2.csv
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEVERITY = {"E1": "chinh", "E2": "chinh", "E3": "chinh", "E4": "chinh", "E5": "nang",
            "E6": "chinh", "E7": "chinh", "E8": "nhe", "E9": "chinh"}
R1_COLS = ("round,lat,frame,box_id,class,tac_gia,nguoi_kiem,luot,ma_loi,muc,da_sua,nguon_loi,"
           "ghi_chu").split(",")
R2_COLS = R1_COLS + ["co_bi_script_co"]
TOOL = "MAY-do_nghiem"
EVIDENCE = {
    "E1": "truc lech A/{b} do so voi truc chinh cum diem (nguong 45 do)",
    "E2": "day lech mat duong A/{a} m, B/{c} m (nguong 0,30 m)",
    "E3": "kich thuoc ngoai Bang 4.3 ± 15% theo phuong A",
    "E4": "Car vung ranh gioi ban tai/van (l >= 5,6 m hoac h >= 2,15 m)",
    "E6": "{d} diem trong hop (nguong 5)",
    "E7": "tam lech cum diem A/{e} m, B/{f} m (nguong 0,30 m)",
    "E8": "{d} diem, < 40% median cung lop trong 15 m; occluded dang = 0",
    "E9": "hai hop cung lop chong IoU {g}",
}


def rows(path):
    if not Path(path).is_file():
        raise SystemExit(f"khong tim thay {path}")
    with Path(path).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def codes_of(cell):
    return [c for c in (cell or "").split("|") if c]


def keyed(table):
    return {(r["lat"], r["frame"], r["box_id"]): r for r in table}


def evidence(code, row):
    fields = {"a": row.get("ho_day_A", "") or "-", "b": row.get("truc_lech_A", "") or "-",
              "c": row.get("ho_day_B", "") or "-", "d": row.get("npts", "") or "0",
              "e": row.get("tam_lech_A", "") or "-", "f": row.get("tam_lech_B", "") or "-",
              "g": row.get("IoU_max", "") or "0"}
    return EVIDENCE[code].format(**fields)


def build(base, after, second, frames, sched, snap_base="snapshots/r0_L<n>.csv",
          snap_after="snapshots/may_gate1_L<n>.csv"):
    r1, r2 = [], []
    keyed_after, keyed_second = keyed(after), keyed(second)
    summary = defaultdict(Counter)
    for row in base:
        me = keyed_after.get((row["lat"], row["frame"], row["box_id"]))
        confirmed = set(codes_of(row["xac_minh"]))
        for code in codes_of(row["ma_loi"]):
            if code not in confirmed:
                summary[row["lat"]]["cho_phan_xu"] += 1
            fixed = bool(me) and code not in set(codes_of(me["ma_loi"]))
            if fixed:
                summary[row["lat"]]["da_sua"] += 1
            r1.append({
                "round": "1", "lat": row["lat"], "frame": row["frame"], "box_id": row["box_id"],
                "class": row["class"], "tac_gia": sched[row["lat"]]["T"], "nguoi_kiem": TOOL,
                "luot": "2" if code in confirmed else "3", "ma_loi": code,
                "muc": SEVERITY[code], "da_sua": "co" if fixed else "khong", "nguon_loi": "PL",
                "ghi_chu": f"{evidence(code, row)}; do may 11/12 tren {snap_base.replace('<n>', row['lat'])}, "
                           f"nguoi kiem can xac lai bang camera/4 view."})
            summary[row["lat"]]["dong"] += 1
            summary[row["lat"]]["ma_" + code] += 1
    for row in frames:
        match = re.search(r"(\d+) cum khong hop phu", row.get("bang_chung", ""))
        n = int(match.group(1)) if match else 0
        if not n:
            continue
        r1.append({"round": "1", "lat": row["lat"], "frame": row["frame"], "box_id": "",
                   "class": "chua_ro", "tac_gia": sched[row["lat"]]["T"], "nguoi_kiem": TOOL,
                   "luot": "3", "ma_loi": "E5", "muc": "nang", "da_sua": "khong", "nguon_loi": "PL",
                   "ghi_chu": f"{n} cum diem >=12 diem, kich thuoc 1,2-7,0 m, tam <= 30 m khong hop "
                              f"nao phu tren {snap_base.replace('<n>', row['lat'])}; chi tiet "
                              f"trong qc5-frames.csv, can camera xac dinh lop."})
        summary[row["lat"]]["dong"] += 1
        summary[row["lat"]]["ma_E5"] += 1
    for row in after:
        me = keyed_second.get((row["lat"], row["frame"], row["box_id"]))
        confirmed = set(codes_of(row["xac_minh"]))
        for code in codes_of(row["ma_loi"]):
            fixed = bool(me) and code not in set(codes_of(me["ma_loi"]))
            r2.append({
                "round": "2", "lat": row["lat"], "frame": row["frame"], "box_id": row["box_id"],
                "class": row["class"], "tac_gia": sched[row["lat"]]["T"], "nguoi_kiem": TOOL,
                "luot": "2" if code in confirmed else "3", "ma_loi": code,
                "muc": SEVERITY[code], "da_sua": "co" if fixed else "khong", "nguon_loi": "PL",
                "co_bi_script_co": "co",
                "ghi_chu": f"con lai sau cong QC vong 1: {evidence(code, row)}; do may 11/12 tren "
                           f"{snap_after.replace('<n>', row['lat'])}; tiep tuc xac minh camera."})
            summary[row["lat"]]["dong_v2"] += 1
            summary[row["lat"]]["v2_" + ("da_sua" if fixed else "giu_lai")] += 1
    return r1, r2, summary


def write(path, cols, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, cols, lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)


def merge_human(existing, machine, tool):
    """Giu dong do nguoi ghi; chi them/nhap dong may, khong xoa bang chung cua nguoi."""
    human = [r for r in existing if r.get("nguoi_kiem") and r["nguoi_kiem"] != tool]
    seen = {(r.get("round"), r.get("lat"), r.get("frame"), r.get("box_id"), r.get("ma_loi"))
            for r in human}
    return human + [r for r in machine
                    if (r["round"], r["lat"], r["frame"], r["box_id"], r["ma_loi"]) not in seen], len(human)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base", type=Path, default=Path("ket-qua/do_nghiem_r0.csv"))
    parser.add_argument("--after", type=Path, default=Path("local/do_nghiem_gate1.csv"))
    parser.add_argument("--second", type=Path, default=Path("local/do_nghiem_gate2.csv"))
    parser.add_argument("--frames", type=Path, default=Path("ket-qua/qc5-frames.csv"))
    parser.add_argument("--schedule", type=Path, default=Path("ket-qua/schedule.csv"))
    parser.add_argument("--out-dir", type=Path, default=Path("ket-qua"))
    parser.add_argument("--summary", type=Path, default=Path("local/audit_summary.json"))
    parser.add_argument("--snap-base", default="snapshots/r0_L<n>.csv")
    parser.add_argument("--snap-after", default="snapshots/may_gate1_L<n>.csv")
    args = parser.parse_args(argv)
    rel = lambda p: p if p.is_absolute() else ROOT / p
    sched = {r["lat"]: r for r in rows(rel(args.schedule))}
    r1, r2, summary = build(rows(rel(args.base)), rows(rel(args.after)), rows(rel(args.second)),
                            rows(rel(args.frames)), sched, args.snap_base, args.snap_after)
    out = rel(args.out_dir)
    for name, cols, data in (("audit_log_r1.csv", R1_COLS, r1), ("audit_log_r2.csv", R2_COLS, r2)):
        target = out / name
        existing = rows(target) if target.is_file() else []
        data, kept = merge_human(existing, data, TOOL)
        if kept:
            print(f"{name}: giu {kept} dong do nguoi ghi, cong {len(data) - kept} dong may")
        write(target, cols, data)
    payload = {
        "dong_r1": len(r1), "dong_r2": len(r2),
        "ma_r1": dict(Counter(r["ma_loi"] for r in r1)),
        "ma_r2": dict(Counter(r["ma_loi"] for r in r2)),
        "da_sua_r1": {"co": sum(r["da_sua"] == "co" for r in r1),
                      "khong": sum(r["da_sua"] == "khong" for r in r1)},
        "da_sua_r2": {"co": sum(r["da_sua"] == "co" for r in r2),
                      "khong": sum(r["da_sua"] == "khong" for r in r2)},
        "cho_phan_xu": {k: v["cho_phan_xu"] for k, v in summary.items()},
        "theo_phan_viec": {k: dict(sorted(v.items())) for k, v in sorted(summary.items())},
    }
    rel(args.summary).parent.mkdir(parents=True, exist_ok=True)
    rel(args.summary).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
