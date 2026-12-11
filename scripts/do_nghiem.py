"""Do kiem dinh pre-label r0 bang hai phuong doc lap, dem E5 nghi ngai, sinh ban hieu chinh.

    python scripts/do_nghiem.py --data-vf "DUONG_DAN_DATA_VF" [--correct-out local/snapshots-r0fix] [--qc-out ket-qua/qc5.csv] [--seed 20261210]

Tep ra: ket-qua/do_nghiem_r0.csv - moi hop mot dong, chi so phuong A (giong luat checks.py) va
phuong B doc lap, cot xac_minh / nghi_nho / ket_luan; JSON tong hop tren stdout; tuy chon ghi ban
hieu chinh (nut day, dua tam, xoay truc, chan kich thuoc) va qc5.csv theo han ngach.
Chi so E5 o day la nghi ngai: cum diem khong hop nao phu, phai soi camera moi xac minh du.
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
RULE_OF = {"E1": "R-TTV-04", "E2": "R-TTV-01", "E3": "R-TTV-02", "E4": "R-TTV-07",
           "E6": "R-TTV-03/06", "E7": "R-TTV-05", "E8": "R-TTV-08", "E9": "R-TTV-09"}
GAP_T, OFF_T, AXIS_T, MARGIN = 0.30, 0.30, math.radians(45), 0.15
DUP_A, DUP_B, MIN_PTS = 0.30, 0.45, 5


def load(path):
    spec = importlib.util.spec_from_file_location("group_checks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rows_of(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def pct(array, q):
    return float(np.percentile(array, q)) if len(array) else float("nan")


def footprint(points, box):
    dx = points[:, 0] - box["x"]
    dy = points[:, 1] - box["y"]
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    return abs(c * dx + s * dy), abs(-s * dx + c * dy)


def in_box(points, box, grow=0.0):
    u, v = footprint(points, box)
    z = points[:, 2]
    return points[(u <= box["l"] / 2 + grow) & (v <= box["w"] / 2 + grow)
                  & (abs(z - box["z"]) <= box["h"] / 2 + grow)]


def ring_ground(points, box, ring, q):
    u, v = footprint(points, box)
    l, w = box["l"] / 2, box["w"] / 2
    z = points[:, 2][(u <= l + ring) & (v <= w + ring) & ((u > l) | (v > w))]
    return float(np.percentile(z, q)) if len(z) >= 12 else None


def blob_axis(points, box, above=0.0, elong=2.0):
    sel = points[(points[:, 2] >= box["z"] - box["h"] / 2 + above)
                 & (np.hypot(points[:, 0] - box["x"], points[:, 1] - box["y"])
                    <= max(box["l"], box["w"]) / 2)]
    if len(sel) < 12:
        return None
    cov = np.cov(sel[:, 0], sel[:, 1])
    if not np.all(np.isfinite(cov)):
        return None
    vals, vecs = np.linalg.eigh(cov)
    if vals[0] <= 0 or vals[1] / vals[0] < elong:
        return None
    return math.atan2(vecs[1, -1], vecs[0, -1])


def axis_delta(a, b):
    d = abs(a - b) % math.pi
    return min(d, math.pi - d)


def offset_from_centre(points, box, lo, hi):
    sel = in_box(points, box)
    if len(sel) < 8:
        return None
    u, v = sel[:, 0] - box["x"], sel[:, 1] - box["y"]
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    au, av = c * u + s * v, -s * u + c * v
    mid = lambda a: (pct(a, hi) + pct(a, lo)) / 2
    return max(abs(mid(au)), abs(mid(av)))


def shift_vector(points, box, lo=2, hi=98):
    sel = in_box(points, box)
    if len(sel) < 8:
        return None, None
    u, v = sel[:, 0] - box["x"], sel[:, 1] - box["y"]
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    au, av = c * u + s * v, -s * u + c * v
    return (pct(au, hi) + pct(au, lo)) / 2, (pct(av, hi) + pct(av, lo)) / 2


def e5_candidates(points, boxes, ground, limit=30.0, cell=0.7):
    """Cum diem dang vat (1,2-7,0 m, >= 12 diem, <= 30 m) khong hộp nào phu -> nghi E5."""
    z = points[:, 2]
    pts = points[(z >= ground + 0.35) & (z <= ground + 2.3)]
    if len(pts) < 12:
        return []
    keep = np.hypot(pts[:, 0], pts[:, 1]) <= limit
    pts = pts[keep]
    if len(pts) < 12:
        return []
    cells = defaultdict(int)
    for x, y in np.floor(pts[:, :2] / cell).astype(int):
        cells[(int(x), int(y))] += 1
    live = {k for k, n in cells.items() if n >= 2}
    seen, found = set(), []
    centres = [(b["x"], b["y"], max(b["l"], b["w"]) / 2) for b in boxes]
    for start in live:
        if start in seen:
            continue
        stack, group = [start], []
        seen.add(start)
        while stack:
            kx, ky = stack.pop()
            group.append((kx, ky))
            for gx in range(kx - 1, kx + 2):
                for gy in range(ky - 1, ky + 2):
                    if (gx, gy) in live and (gx, gy) not in seen:
                        seen.add((gx, gy))
                        stack.append((gx, gy))
        xs = [k[0] for k in group]
        ys = [k[1] for k in group]
        span = max(max(xs) - min(xs) + 1, max(ys) - min(ys) + 1) * cell
        count = sum(cells[k] for k in group)
        if not 1.2 <= span <= 7.0 or count < 12:
            continue
        cx, cy = (min(xs) + max(xs) + 1) * cell / 2, (min(ys) + max(ys) + 1) * cell / 2
        if any(math.hypot(cx - bx, cy - by) <= rad + 0.9 for bx, by, rad in centres):
            continue
        found.append(round(math.hypot(cx, cy), 1))
    return found

def measure(checks, points, box, ctx, ground_frame):
    """(ma loi phuong A, xac minh ca hai phuong, nghi nho, chi so tho)."""
    npts = len(in_box(points, box))
    ga, gb = ctx.ground_z(box), ring_ground(points, box, 2.5, 10)
    bottom = box["z"] - box["h"] / 2
    gap_a = None if ga is None else bottom - ga
    gap_b = None if gb is None else bottom - gb
    off_a = offset_from_centre(points, box, 2, 98)
    off_b = offset_from_centre(points, box, 5, 95)
    ax_a = None
    axisA = blob_axis(points, box, above=0.0, elong=1.6)
    if axisA is not None:
        ax_a = axis_delta(box["yaw"], axisA)
    axisB = blob_axis(points, box, above=0.25, elong=2.0)
    ax_b = None if axisB is None else axis_delta(box["yaw"], axisB)
    codes, confirm, doubt = [], [], []
    if gap_a is not None and abs(gap_a) > GAP_T:
        codes.append("E2")
        (confirm if gap_b is not None and abs(gap_b) > GAP_T else doubt).append("E2")
    if off_a is not None and off_a > OFF_T:
        codes.append("E7")
        (confirm if off_b is not None and off_b > OFF_T else doubt).append("E7")
    if ax_a is not None and ax_a > AXIS_T:
        codes.append("E1")
        (confirm if ax_b is not None and ax_b > AXIS_T else doubt).append("E1")
    if npts < MIN_PTS:
        codes.append("E6")
        (confirm if len(in_box(points, box, grow=0.3)) < MIN_PTS else doubt).append("E6")
    band = checks.SIZES[box["cls"]]
    wide = [k for k, value, lim in zip("lwh", (box["l"], box["w"], box["h"]), band)
            if not (1 - MARGIN) * lim[0] <= value <= (1 + MARGIN) * lim[1]]
    tight = [k for k, value, lim in zip("lwh", (box["l"], box["w"], box["h"]), band)
             if not 0.9 * lim[0] <= value <= 1.1 * lim[1]]
    if wide:
        codes.append("E3")
        (confirm if tight else doubt).append("E3")
    if box["cls"] == "Car" and (box["l"] >= 5.6 or box["h"] >= 2.15):
        codes.append("E4")
        confirm.append("E4")
    peers = [o for o in ctx.boxes if o["id"] != box["id"] and o["cls"] == box["cls"]
             and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= box["l"]]
    iou = max([checks.bev_iou(box, o) for o in peers], default=0.0)
    if iou > DUP_A:
        codes.append("E9")
        (confirm if iou > DUP_B else doubt).append("E9")
    if not box["occluded"]:
        same = [o for o in ctx.boxes if o["id"] != box["id"] and o["cls"] == box["cls"]
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= 15]
        if len(same) >= 3:
            med = statistics.median(len(in_box(points, o)) for o in same)
            if med >= 2 * MIN_PTS and npts < 0.4 * med:
                codes.append("E8")
                (confirm if npts < 0.3 * med else doubt).append("E8")
    metrics = dict(npts=npts, gap_a=gap_a, gap_b=gap_b, off_a=off_a, off_b=off_b,
                   ax_a=ax_a, ax_b=ax_b, iou=iou)
    return codes, confirm, doubt, metrics


def fix_box(checks, points, box, ground_frame):
    """Hieu chinh tat ca: xoay theo truc diem, dua tam, chan kich thuoc, nut day xuong nen."""
    b = dict(box)
    axis = blob_axis(points, b, above=0.25, elong=2.0)
    if axis is not None and axis_delta(b["yaw"], axis) > math.radians(20):
        b["yaw"] = float(axis) % math.tau
    du, dv = shift_vector(points, b)
    if du is not None and (abs(du) > OFF_T or abs(dv) > OFF_T):
        c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
        b["x"], b["y"] = b["x"] + c * du - s * dv, b["y"] + s * du + c * dv
    for key, (low, high) in zip("lwh", checks.SIZES[b["cls"]]):
        b[key] = min(max(float(b[key]), low), high)
    ground = ring_ground(points, b, 2.5, 5)
    b["z"] = (ground if ground is not None else ground_frame) + b["h"] / 2
    b["yaw"] = float(b["yaw"]) % math.tau
    return b


def flags_of(checks, points, rows):
    """Dem co cua 10 luat tren mot tap hop (dung sau khi hieu chinh)."""
    ctx = checks.Context(points, rows)
    rules = [fn for name, fn in vars(checks).items() if name.startswith("rule_") and callable(fn)]
    out = Counter()
    for box in rows:
        for rule in rules:
            for code in rule(box, ctx):
                out[code] += 1
    return out

def rnd(value, digits=3):
    return "" if value is None or not math.isfinite(value) else round(value, digits)


def jn(items):
    return "|".join(sorted(set(items)))


def write_qc(args, schedule, table):
    """qc5.csv: mau theo han ngach, ket luan bang so do hai phuong, ca lech ghi ambiguous_pending."""
    rng = random.Random(args.seed)
    pool = list(table)
    rng.shuffle(pool)
    chosen = set()
    for part in schedule:
        same = [m for m in pool if m["lat"] == part]
        chosen.update((m["lat"], m["frame"], m["box_id"]) for m in same[:12])
    rest = [m for m in pool if (m["lat"], m["frame"], m["box_id"]) not in chosen]
    while len(chosen) < 60 and rest:
        chosen.add((rest[0]["lat"], rest[0]["frame"], rest[0]["box_id"]))
        rest.pop(0)
    sheet = sorted((m for m in table if (m["lat"], m["frame"], m["box_id"]) in chosen),
                   key=lambda m: (m["lat"], m["frame"], int(m["box_id"][1:]) if m["box_id"][1:].isdigit() else 0,
                                   m["box_id"]))
    QC = ("qc_id,lat,frame,box_id,class,dist_m,dung_sai,ma_loi,muc,rule_id,ambiguous_pending,"
          "ghi_chu").split(",")
    args.qc_out.parent.mkdir(parents=True, exist_ok=True)
    with args.qc_out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, QC, lineterminator="\n")
        writer.writeheader()
        for i, m in enumerate(sheet, 1):
            codes = [c for c in m["ma_loi"].split("|") if c]
            confirmed = [c for c in m["xac_minh"].split("|") if c]
            pending = m["ket_luan"] in {"nghi_co_nham", "sai_mot_phan"}
            writer.writerow({
                "qc_id": i, "lat": m["lat"], "frame": m["frame"], "box_id": m["box_id"],
                "class": m["class"], "dist_m": m["dist_m"],
                "dung_sai": "sai" if confirmed else "dung",
                "ma_loi": jn(confirmed or codes),
                "muc": ("nang" if {"E1", "E4"} & set(confirmed) else "chinh") if confirmed else "",
                "rule_id": "|".join(sorted(RULE_OF.get(c, c) for c in (confirmed or codes))),
                "ambiguous_pending": "yes" if pending else "no",
                "ghi_chu": ("do hai phuong phap 11/12: ho day A/B={};{} m, tam lech A/B={};{} m, "
                            "diem trong hop={}. Nguoi kiem phai soi camera tai T7 truoc khi ky.").format(
                    m["ho_day_A"] or "—", m["ho_day_B"] or "—", m["tam_lech_A"] or "—",
                    m["tam_lech_B"] or "—", m["npts"]),
            })
    return len(sheet)

def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-vf", type=Path, required=True)
    parser.add_argument("--schedule", type=Path, default=Path("ket-qua/schedule.csv"))
    parser.add_argument("--snapshots", type=Path, default=Path("ket-qua/snapshots"))
    parser.add_argument("--prefix", default="r0_", help="Tien to tep dau vao: <prefix><lat>.csv")
    parser.add_argument("--correct-prefix", default="r0fix_", help="Tien to tep dau ra")
    parser.add_argument("--checks", type=Path, default=Path("ket-qua/checks.py"))
    parser.add_argument("--out", type=Path, default=Path("ket-qua/do_nghiem_r0.csv"))
    parser.add_argument("--correct-out", type=Path)
    parser.add_argument("--qc-out", type=Path)
    parser.add_argument("--seed", type=int, default=20261210)
    args = parser.parse_args(argv)
    rel = lambda path: None if path is None else (path if path.is_absolute() else ROOT / path)
    args.data_vf, args.schedule = rel(args.data_vf), rel(args.schedule)
    args.snapshots, args.checks = rel(args.snapshots), rel(args.checks)
    args.out, args.correct_out, args.qc_out = rel(args.out), rel(args.correct_out), rel(args.qc_out)
    if not args.data_vf.is_dir():
        raise SystemExit(f"--data-vf {args.data_vf} không tồn tại")

    checks = load(args.checks)
    schedule = {row["lat"]: row["frames"].split() for row in rows_of(args.schedule)}
    table, stat = [], Counter()
    per_part, e5 = defaultdict(Counter), Counter()
    after, after_total = defaultdict(Counter), Counter()
    for lat, frames in sorted(schedule.items()):
        boxes_by_frame = checks.load_snapshot(args.snapshots / f"{args.prefix}{lat}.csv")
        fixed_rows = []
        for frame in frames:
            rows = boxes_by_frame.get(frame, [])
            if not rows:
                continue
            points = checks.load_points(args.data_vf, frame)
            ctx = checks.Context(points, rows)
            ground_frame = pct(points[:, 2], 2)
            for box in rows:
                codes, confirm, doubt, m = measure(checks, points, box, ctx, ground_frame)
                verdict = ("sai" if confirm and not doubt else
                           "nghi_co_nham" if doubt and not confirm else
                           "sai_mot_phan" if confirm and doubt else "dung")
                for code in codes:
                    stat[code] += 1
                for code in confirm:
                    stat[code + ":x"] += 1
                for code in doubt:
                    stat[code + ":n"] += 1
                per_part[lat].update(boxes=1, flag=bool(codes), confirm=bool(confirm),
                                     doubt=bool(doubt and not confirm), sai=verdict == "sai")
                table.append({"lat": lat, "frame": frame, "box_id": box["id"], "class": box["cls"],
                              "dist_m": round(math.hypot(box["x"], box["y"]), 1), "npts": m["npts"],
                              "ho_day_A": rnd(m["gap_a"]), "ho_day_B": rnd(m["gap_b"]),
                              "tam_lech_A": rnd(m["off_a"]), "tam_lech_B": rnd(m["off_b"]),
                              "truc_lech_A": rnd(math.degrees(m["ax_a"]) if m["ax_a"] is not None else None, 1),
                              "truc_lech_B": rnd(math.degrees(m["ax_b"]) if m["ax_b"] is not None else None, 1),
                              "IoU_max": round(m["iou"], 3), "ma_loi": jn(codes),
                              "xac_minh": jn(confirm), "nghi_nho": jn(doubt), "ket_luan": verdict})
            for d in e5_candidates(points, rows, ground_frame):
                e5[frame] += 1
            if args.correct_out:
                fixed = [fix_box(checks, points, box, ground_frame) for box in rows]
                fixed_rows.extend(fixed)
                for code, n in flags_of(checks, points, fixed).items():
                    after[lat][code] += n
                    after_total[code] += n
        if args.correct_out and fixed_rows:
            target = args.correct_out / f"{args.correct_prefix}{lat}.csv"
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, FIELDS, lineterminator="\n")
                writer.writeheader()
                for b in sorted(fixed_rows, key=lambda x: (x["frame"], str(x["id"]))):
                    writer.writerow({"frame": b["frame"], "id": b["id"],
                                     "class": b["cls"], "x": round(b["x"], 4), "y": round(b["y"], 4),
                                     "z": round(b["z"], 4), "l": round(b["l"], 4), "w": round(b["w"], 4),
                                     "h": round(b["h"], 4), "yaw": round(b["yaw"] % math.tau, 6),
                                     "occluded": int(bool(b["occluded"]))})

    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, list(table[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)
    qc_rows = write_qc(args, schedule, table) if args.qc_out else 0

    summary = {
        "boxes": sum(s["boxes"] for s in per_part.values()),
        "duoc_co": sum(s["flag"] for s in per_part.values()),
        "xac_minh_hai_phuong": sum(s["confirm"] for s in per_part.values()),
        "nghi_co_nham": sum(s["doubt"] for s in per_part.values()),
        "hop_khong_co": sum(s["boxes"] - s["flag"] for s in per_part.values()),
        "theo_ma": {code: {"co": n, "xac_minh": stat.get(code + ":x", 0),
                           "nghi_nho": stat.get(code + ":n", 0),
                           "precision_do_duoc": round(stat.get(code + ":x", 0) / n, 3)}
                    for code, n in sorted(stat.items()) if ":" not in code and n},
        "moi_phan_viec": {lat: dict(sorted(s.items())) for lat, s in sorted(per_part.items())},
        "E5_nghi_theo_frame": dict(sorted(e5.items(), key=lambda kv: -kv[1])),
        "tong_E5_nghi": sum(e5.values()),
        "ban_hieu_chinh": sorted(str(q.relative_to(ROOT)).replace("\\", "/")
                                 for q in (args.correct_out.glob("*.csv") if args.correct_out else [])),
        "co_truoc_hieu_chinh": sum(stat[c] for c in stat if ":" not in c),
        "co_sau_hieu_chinh": {"tong": sum(after_total.values()),
                              "theo_ma": {k: v for k, v in sorted(after_total.items())},
                              "moi_phan_viec": {lat: dict(sorted(c.items())) for lat, c in sorted(after.items())}},
        "qc5_rows": qc_rows,
        "tep_do": str(args.out.relative_to(ROOT)).replace("\\", "/"),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())