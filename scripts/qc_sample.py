"""Bốc mẫu QC 5 từ bộ snapshot v1 theo hạn ngạch, xuất dòng điền sẵn cho ket-qua/qc5.csv.

Dùng ở T7, sau khi đã khóa snapshot K2 và chốt seed:

    python scripts/qc_sample.py --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --round 2 --seed 2407 --hard-frames local/hard.txt --out ket-qua/qc5.csv

Hạn ngạch mặc định theo mục 8.5 của hướng dẫn lab: >= 60 hộp duy nhất, >= 10 mỗi phần việc,
>= 6 hộp ở frame khó, >= 1 Truck/Bus nếu lô có, lấy cả dải 30-50 m. Tệp ra giữ đúng cột của
docs/qc5.csv; người kiểm điền dung_sai, ma_loi, muc, rule_id, ambiguous_pending, ghi_chu.
Bảng hạn ngạch in ra stderr để dán vào decision.md. Không tự đổi seed giữa chừng: đổi seed là
một lần bốc mẫu mới và phải ghi lại.
"""

import argparse
import csv
import io
import math
from pathlib import Path
import random
import sys

QC_FIELDS = ("qc_id,lat,frame,box_id,class,dist_m,dung_sai,ma_loi,muc,rule_id,"
             "ambiguous_pending,ghi_chu").split(",")
SNAPSHOT_FIELDS = {"frame", "id", "class", "x", "y", "z", "l", "w", "h", "yaw", "occluded"}
RANGE_M, FAR_M = 50.0, 30.0
BIG_CLASSES = {"Truck", "Bus"}


def load_pool(snapshots, parts, round_number):
    """Ứng viên = một hộp duy nhất còn trong phạm vi 50 m của snapshot K2 đã khóa."""
    pool, outside = [], 0
    for part in parts:
        path = snapshots / f"r{round_number}_{part}_K2.csv"
        with path.open(newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if not SNAPSHOT_FIELDS <= set(reader.fieldnames or ()):
                raise ValueError(f"{path}: thiếu cột snapshot")
            for row in reader:
                dist = math.hypot(float(row["x"]), float(row["y"]))
                if dist > RANGE_M:
                    outside += 1
                    continue
                pool.append((part, row["frame"], row["id"], row["class"], round(dist, 1)))
    if not pool:
        raise ValueError("Snapshot K2 không còn hộp nào trong 50 m")
    return pool, outside


def draw(pool, rng, chosen, pred, want):
    """Bổ sung ngẫu nhiên các ứng viên thoả `pred` cho tới khi tổng số thoả đạt `want`."""
    rest = [c for c in pool if pred(c) and c not in chosen]
    rng.shuffle(rest)
    hit = sum(1 for c in chosen if pred(c))
    chosen.update(rest[:max(0, want - hit)])


def build_sample(pool, rng, parts, args, hard):
    chosen = set()
    for part in parts:
        draw(pool, rng, chosen, lambda c, p=part: c[0] == p, args.per_part)
    if hard:
        draw(pool, rng, chosen, lambda c: c[1] in hard, args.hard_min)
    if any(c[3] in BIG_CLASSES for c in pool):
        draw(pool, rng, chosen, lambda c: c[3] in BIG_CLASSES, 1)
    if any(c[4] > FAR_M for c in pool):
        draw(pool, rng, chosen, lambda c: c[4] > FAR_M, 1)
    draw(pool, rng, chosen, lambda c: True, args.n)
    return sorted(chosen, key=lambda c: (c[0], c[1], int(c[2]) if c[2].isdigit() else 0, c[2]))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--snapshots", type=Path, required=True)
    parser.add_argument("--schedule", type=Path, required=True)
    parser.add_argument("--round", choices=("1", "2"), default="2")
    parser.add_argument("--seed", type=int, required=True,
                        help="SEED coach cấp hoặc seed nhóm tự chốt; ghi cả vào decision.md")
    parser.add_argument("--n", type=int, default=60)
    parser.add_argument("--per-part", type=int, default=10)
    parser.add_argument("--hard-min", type=int, default=6)
    parser.add_argument("--hard-frames", type=Path, help="Mỗi dòng một mã frame khó coach chỉ định")
    parser.add_argument("--out", type=Path, help="Ghi CSV UTF-8 trực tiếp vào tệp")
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    with args.schedule.open(newline="", encoding="utf-8-sig") as handle:
        parts = [row["lat"] for row in csv.DictReader(handle)]
    rng = random.Random(args.seed)
    hard = set(args.hard_frames.read_text(encoding="utf-8-sig").split()) if args.hard_frames else set()
    try:
        if not parts:
            raise ValueError("Lịch chuyền không có phần việc nào")
        pool, outside = load_pool(args.snapshots, parts, args.round)
        rows = build_sample(pool, rng, parts, args, hard)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")

    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(QC_FIELDS)
    for i, row in enumerate(rows, 1):
        writer.writerow((i, *row, "", "", "", "", "", ""))
    text = buffer.getvalue()
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8", newline="")
    else:
        sys.stdout.write(text)

    per_part = {p: sum(1 for r in rows if r[0] == p) for p in parts}
    pool_big = sum(1 for c in pool if c[3] in BIG_CLASSES)
    pool_far = sum(1 for c in pool if c[4] > FAR_M)
    short = [] if len(rows) >= args.n else [f"tổng {len(rows)}/{args.n}"]
    short += [f"{p} {per_part[p]}/{args.per_part}" for p in parts if per_part[p] < args.per_part]
    if hard:
        got = sum(1 for r in rows if r[1] in hard)
        short += [] if got >= args.hard_min else [f"frame khó {got}/{args.hard_min}"]
    note = []
    if not pool_big:
        note.append("lô không có Truck/Bus nên hạn ngạch >= 1 không áp dụng")
    if not pool_far:
        note.append("lô không có hộp dải 30-50 m")
    summary = [
        f"snapshot: r{args.round}_L*_K2.csv của {', '.join(parts)}",
        f"seed={args.seed}",
        f"hộp trong 50 m={len(pool)}", f"ngoài phạm vi={outside}", f"đã bốc={len(rows)}",
        f"theo phần việc={per_part}",
        f"Truck/Bus={sum(1 for r in rows if r[3] in BIG_CLASSES)}",
        f"dải 30-50 m={sum(1 for r in rows if r[4] > FAR_M)}",
        f"frame khó đã dùng={sorted({r[1] for r in rows if r[1] in hard}) or '-'}",
        *(f"ghi chú: {n}" for n in note),
        "THIẾU HẠN NGẠCH: " + ", ".join(short) if short else "Đủ hạn ngạch mẫu cuboid.",
    ]
    print("\n".join(summary), file=sys.stderr)


if __name__ == "__main__":
    main()
