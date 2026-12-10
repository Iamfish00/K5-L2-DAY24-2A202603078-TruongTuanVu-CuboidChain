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

Lay task ID dung theo **tap frame**, khong theo ten:

    python scripts/snapshot_all.py --find-tasks            # doi chieu voi ket-qua/schedule.csv
    python scripts/snapshot_all.py --find-tasks --match DAY24

Lenh nay ghi `local/task_ids.csv` (lat, task_id, task_name, frames) va in dong
`--tasks 20,21,22,23,24` de dan/coppy. Sau do xuat bang file ghi bam:

    python scripts/snapshot_all.py --round 1 --stage T --tasks-file local/task_ids.csv
"""

from __future__ import annotations

import argparse
import csv
import getpass
import os
import subprocess
import sys
from pathlib import Path

def _repo_root() -> Path:
    """Tim goc repo gan nhat co ca ket-qua/ va scripts/ (de chay duoc tu local/dung-cu)."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "ket-qua").is_dir() and (parent / "scripts").is_dir():
            return parent
    return Path(__file__).resolve().parents[1]

ROOT = _repo_root()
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


def ask_credentials(args, dry=False):
    """Lay (user, password) tu bien moi truong hoac prompt; khong ghi mat khau ra dia."""
    user = args.user or os.environ.get("CVAT_USER") or (
        "u" if dry else input("Tên đăng nhập CVAT: ").strip())
    if dry:
        return user or "TEN_DANG_NHAP", ""
    secret = os.environ.get("CVAT_PASSWORD") or getpass.getpass(f"Mật khẩu CVAT cho {user}@{args.host}: ")
    if not (user and secret):
        raise SystemExit("Tên đăng nhập hoặc mật khẩu rỗng.")
    return user, secret


def find_tasks(args, out_parts):
    """Map task ID -> phần việc theo ĐÚNG tập frame, không đoán theo tên task."""
    try:
        from cvat_sdk import make_client
    except ImportError:
        raise SystemExit("Thiếu cvat-sdk: python -m pip install -r requirements.txt \"cvat-sdk==2.83.*\"")
    allowed = frames_of(args.schedule)
    user, secret = ask_credentials(args)
    rows = []
    with make_client(args.host, credentials=(user, secret)) as client:
        for stub in list(client.tasks.list()):
            name = (getattr(stub, "name", "") or "")
            if args.match and args.match.lower() not in name.lower():
                continue
            task = client.tasks.retrieve(stub.id)
            frames = [Path(f.name).stem.removesuffix("_pcd") for f in task.get_meta().frames]
            shapes = len(task.get_annotations().shapes)
            part = next((p for p in out_parts if set(frames) == allowed[p]), "")
            rows.append((part, str(stub.id), name, frames, shapes))
    print("\n| Phần | Task ID | Tên task | Số hộp | Nhận xét |")
    print("| --- | ---: | --- | ---: | --- |")
    for part, tid, name, frames, shapes in rows:
        note = "khớp 6 frame của phần việc" if part else f"KHÔNG khớp phần việc nào ({len(frames)} frame)"
        print(f"| {part or '-'} | {tid} | {name} | {shapes} | {note} |")
    found = {r[0] for r in rows if r[0]}
    for part in [p for p in out_parts if p not in found]:
        print(f"| {part} | — | (chưa có task đúng 6 frame) | — | chạy day24_setup.py bỏ --r0-only |")
    ids = {r[0]: r[1] for r in rows if r[0]}
    path = ROOT / "local" / "task_ids.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("lat", "task_id", "task_name", "frames", "shapes"))
        for part in out_parts:
            row = next((r for r in rows if r[0] == part), None)
            writer.writerow((part, ids.get(part, ""), row[2] if row else "",
                             " ".join(row[3]) if row else " ".join(sorted(allowed[part])),
                             row[4] if row else ""))
    print(f"\nĐã ghi {path}")
    if len(ids) == len(out_parts):
        print(f"Xuất lượt: python scripts/snapshot_all.py --round 1 --stage T --tasks {','.join(ids[p] for p in out_parts)}")
        return 0
    print("Chưa đủ task cho mọi phần việc.")
    return 1


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--round", choices=("1", "2"), help="Vòng đang xuất")
    parser.add_argument("--stage", choices=STAGES, help="Lượt vừa xong: R0, T, K1 hoặc K2")
    parser.add_argument("--tasks", help="Task ID theo đúng thứ tự phần việc, ví dụ 20,21,22,23,24")
    parser.add_argument("--tasks-file", type=Path, help="local/task_ids.csv do --find-tasks sinh ra")
    parser.add_argument("--find-tasks", action="store_true",
                        help="Hỏi CVAT, map task -> phần việc theo tập frame khớp lịch, ghi local/task_ids.csv")
    parser.add_argument("--match", default="DAY24", help="Bộ lọc tên task khi --find-tasks")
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
    if args.find_tasks:
        return find_tasks(args, parts)
    if not args.tasks and args.tasks_file:
        path = args.tasks_file if args.tasks_file.is_absolute() else ROOT / args.tasks_file
        with path.open(newline="", encoding="utf-8-sig") as handle:
            by_part = {row["lat"]: row["task_id"] for row in csv.DictReader(handle)}
        lack = [p for p in parts if not by_part.get(p)]
        if lack:
            parser.exit(2, f"{path.name} chưa có task ID cho {', '.join(lack)}. Chạy --find-tasks lại.\n")
        args.tasks = ",".join(by_part[p] for p in parts)
    if args.stage == "R0":
        args.round = "0"
    elif not args.round:
        parser.error("Xuất lượt kiểm cần --round 1 hoặc 2 (hoặc dùng --stage R0 cho bản pre-label)")
    if not args.tasks:
        parser.error("Cần --tasks hoặc --tasks-file (muon lay ID thi dung --find-tasks)")
    ids = [t.strip() for t in args.tasks.split(",") if t.strip()]
    if len(ids) != len(parts):
        parser.exit(2, f"--tasks có {len(ids)} ID nhưng lịch có {len(parts)} phần việc\n")
    if not args.dry_run:
        args.user, password = ask_credentials(args)
    else:
        args.user, password = ask_credentials(args, dry=True)
    env = dict(os.environ, CVAT_PASSWORD=password, PYTHONUTF8="1")
    allowed = frames_of(args.schedule)
    table = []
    for part, task in zip(parts, ids):
        out = args.out_dir / name(args.round, part, args.stage)
        cmd = [sys.executable, "-X", "utf8", str(ROOT / "scripts/export_snapshot.py"),
               "--host", args.host, "--user", args.user, "--task", task, "--out", str(out)]
        if args.dry_run:
            table.append((part, task, out.name, f"python scripts/export_snapshot.py --task {task} "
                          f"--out {out}", True))
            continue
        if out.exists():
            if not args.overwrite:
                extra = sorted(frames_in(out) - allowed[part])
                table.append((part, task, out.name,
                              f"NGOAI LICH: {extra}" if extra else
                              "đã có tệp, giữ nguyên — thêm --overwrite để xuất lại", not extra))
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
            ok = not extra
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
