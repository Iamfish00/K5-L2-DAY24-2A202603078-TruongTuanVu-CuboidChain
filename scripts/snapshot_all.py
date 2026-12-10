"""Xuat ca 5 snapshot cua mot luot kiem — dung ten tup theo ho so Day 24.

Mot luot kiem = 5 phan viec, thay vi goi 5 lan scripts/export_snapshot.py va de sai ten tup:

    python scripts/snapshot_all.py --stage R0 --tasks 20,21,22,23,24     # ban pre-label goc
    python scripts/snapshot_all.py --round 1 --stage T  --tasks 20,21,22,23,24
    python scripts/snapshot_all.py --round 1 --stage K1 --tasks 20,21,22,23,24
    python scripts/snapshot_all.py --round 2 --stage K2 --tasks 20,21,22,23,24

Ten tup sinh ra theo dung quy uoc cua labkit: ket-qua/snapshots/r0_L<n>.csv va
r<round>_L<n>_<T|K1|K2>.csv. Hoi mat khau CVAT MOT lan roi truyen cho 5 luot chay qua bien
moi truong CVAT_PASSWORD, khong ghi mat khau ra dia.

Kiem tra nhanh / xem lenh se chay:

    python scripts/snapshot_all.py --list
    python scripts/snapshot_all.py --round 1 --stage T --tasks 20,21,22,23,24 --dry-run

`--list` bao cao con thieu tep nao trong bo 35 snapshot theo ket-qua/schedule.csv
(khong can ket noi CVAT).
"""

from __future__ import annotations

import argparse
import csv
import getpass
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PASSES = ("T", "K1", "K2")               # ba luot cua mot vong
STAGES = ("R0",) + PASSES                # R0 = bản pre-label gốc, không thuộc vòng nào


def parts_of(schedule: Path) -> list[str]:
    with schedule.open(newline="", encoding="utf-8-sig") as handle:
        return [row["lat"] for row in csv.DictReader(handle)]


def frames_of(schedule: Path) -> dict[str, set[str]]:
    with schedule.open(newline="", encoding="utf-8-sig") as handle:
        return {row["lat"]: set(row["frames"].split()) for row in csv.DictReader(handle)}


def name(round_number: str, part: str, stage: str) -> str:
    """Đúng khuôn tên labkit bắt buộc: r0_L<n>.csv, r<round>_L<n>_<T|K1|K2>.csv."""
    return f"r0_{part}.csv" if stage == "R0" else f"r{round_number}_{part}_{stage}.csv"


def planned(parts: list[str]) -> list[str]:
    """Bộ tệp hồ sơ phải có: r0 mỗi phần việc + 3 lượt × 2 vòng."""
    return ([f"r0_{p}.csv" for p in parts]
            + [name("1", p, s) for s in PASSES for p in parts]
            + [name("2", p, s) for s in PASSES for p in parts])


def report_missing(out_dir: Path, parts: list[str]) -> int:
    missing = [n for n in planned(parts) if not (out_dir / n).is_file() or (out_dir / n).stat().st_size == 0]
    have = len(planned(parts)) - len(missing)
    print(f"Snapshot da co: {have}/{len(planned(parts))} trong {out_dir}")
    if missing:
        print("Con thieu:")
        for n in missing:
            print(f"  - {n}")
    return 0 if not missing else 1


def frames_in(path: Path) -> set[str]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return {row["frame"] for row in csv.DictReader(handle)}


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--round", choices=("1", "2"), help="Vòng đang xuất")
    parser.add_argument("--stage", choices=STAGES, help="Lượt vừa xong: T, K1 hoặc K2")
    parser.add_argument("--tasks", help="Task ID theo thứ tự phần việc, ví dụ 20,21,22,23,24")
    parser.add_argument("--schedule", type=Path, default=Path("ket-qua/schedule.csv"))
    parser.add_argument("--out-dir", type=Path, default=Path("ket-qua/snapshots"))
    parser.add_argument("--host", default="http://localhost:8080")
    parser.add_argument("--user", default=os.environ.get("CVAT_USER") or None)
    parser.add_argument("--overwrite", action="store_true",
                        help="Xoá tệp cũ rồi xuất lại (export_snapshot.py không ghi đè)")
    parser.add_argument("--list", action="store_true", help="Chỉ kiểm tệp còn thiếu theo lịch")
    parser.add_argument("--dry-run", action="store_true", help="In lệnh sẽ chạy, không chạm CVAT")
    args = parser.parse_args(argv)
    args.schedule = args.schedule if args.schedule.is_absolute() else ROOT / args.schedule
    args.out_dir = args.out_dir if args.out_dir.is_absolute() else ROOT / args.out_dir
    args.out_dir.mkdir(parents=True, exist_ok=True)

    if not args.schedule.is_file():
        print(f"Không có {args.schedule}. Chạy scripts/day24_setup.py trước.", file=sys.stderr)
        return 2
    parts = parts_of(args.schedule)
    if args.list:
        return report_missing(args.out_dir, parts)
    if args.stage == "R0":
        args.round = "0"
    elif not args.round:
        parser.error("Xuất lượt kiểm cần --round 1 hoặc 2 (hoặc dùng --stage R0 cho bản pre-label)")
    if not args.tasks:
        parser.error("Cần --tasks theo đúng thứ tự phần việc L1…L5, ví dụ 20,21,22,23,24")
    ids = [t.strip() for t in args.tasks.split(",") if t.strip()]
    if len(ids) != len(parts):
        parser.exit(2, f"--tasks có {len(ids)} ID nhưng lịch có {len(parts)} phần việc\n")
    if not args.dry_run:
        if not args.user:
            args.user = input("Tên đăng nhập CVAT: ").strip()
        args.user = args.user or "?"
        password = os.environ.get("CVAT_PASSWORD") or getpass.getpass(f"Mật khẩu CVAT cho {args.user}: ")
    else:
        args.user = args.user or "TEN_DANG_NHAP"
        password = ""
    env = dict(os.environ, CVAT_PASSWORD=password, PYTHONUTF8="1")
    allowed = frames_of(args.schedule)
    table = []
    for part, task in zip(parts, ids):
        out = args.out_dir / name(args.round, part, args.stage)
        cmd = [sys.executable, "-X", "utf8", str(ROOT / "scripts/export_snapshot.py"),
               "--host", args.host, "--user", args.user, "--task", task, "--out", str(out)]
        if args.dry_run:
            table.append((part, task, out.name, f"python scripts/export_snapshot.py --task {task} "
                          f"--out ket-qua/snapshots/{out.name}", True))
            continue
        if out.exists():
            if not args.overwrite:
                table.append((part, task, out.name,
                              "đã có tệp, giữ nguyên — thêm --overwrite để xuất lại", True))
                continue
            out.unlink()
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", env=env, cwd=ROOT)
        lines = (res.stdout or res.stderr or "").strip().splitlines()
        note = lines[-1] if lines else f"mã lỗi {res.returncode}"
        ok = res.returncode == 0 and out.is_file()
        if ok:
            frames = frames_in(out)
            extra = sorted(frames - allowed[part])
            note += f" · {len(frames)} frame" + (f" · NGOAI LICH: {extra}" if extra else "")
        table.append((part, task, out.name, note, ok))

    where = args.out_dir.relative_to(ROOT) if str(args.out_dir).startswith(str(ROOT)) else args.out_dir
    print(f"\n| Phần | Task | Tệp trong {where} | Kết quả |")
    print("| --- | --- | --- | --- |")
    for part, task, out, note, ok in table:
        print(f"| {part} | {task} | {out} | {note} |")
    failed = [row[2] for row in table if not row[4] and not row[3].startswith("python scripts")]
    if args.dry_run or not failed:
        return 0
    print(f"\nChưa xuất được: {', '.join(failed)}. Xem cột Kết quả (task ID sai, CVAT chưa bật, "
          f"hoặc nhãn đang ở dạng Track thay vì Shape).", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
