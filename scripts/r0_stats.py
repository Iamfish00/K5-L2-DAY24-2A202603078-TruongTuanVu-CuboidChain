"""Thong ke kiem tra duoc cho bo snapshot r0 ( va moi snapshot khac) tu CSV + point cloud neu co.

Muc dich: so trong ho so nhom phai sinh lai duoc bang mot lenh, khong phai chep tay.

    python scripts/r0_stats.py                                   # chi doc CSV trong repo
    python scripts/r0_stats.py --data-vf D:/download/Data-VF/Data-VF   # them co can point cloud
    python scripts/r0_stats.py --snapshots ket-qua/snapshots/r1_L1_T.csv ... --out local/demo.md

Mac dinh ghi `ket-qua/SO-LIEU-R0.md` va, khi co --data-vf, `ket-qua/flags_r0.csv`.
Kiem tra CSV-only: lop, khoang cach, kich thuoc ngoai Bang 4.3 ± 15% (E3), Car/Truck (E4),
hop trung BEV-IoU > 0,3 (E9), occluded, ID trung, frame ngoai lich.
Kiem tra can point cloud (E1 truc dao/nguoc dau, E2 day, E6 thua diem, E7 lech tam, E8 che)
ghi chu ro la do tren ban nao (r0 hay r1/r2) de khong lan voi ket qua nghiem thu.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import math
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import subprocess
import sys

def _repo_root() -> Path:
    """Tim goc repo gan nhat co ca ket-qua/ va scripts/ (de chay duoc tu local/dung-cu)."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "ket-qua").is_dir() and (parent / "scripts").is_dir():
            return parent
    return Path(__file__).resolve().parents[1]

ROOT = _repo_root()
POINT_RULES = {"E1": "R_AXIS, R_REVERSE", "E2": "R_DAY", "E6": "R_PTS, R_GHOST",
               "E7": "R_CENTER", "E8": "R_OCCL", "E3": "R_SIZE", "E4": "R_TYPE", "E9": "R_DUP"}
CODES = ("E1", "E2", "E3", "E4", "E6", "E7", "E8", "E9")
NOTE_DEFAULT = ROOT / "ket-qua" / "r0_nguon.md"


def load_group_checks(path: Path):
    if not path.is_file():
        return None
    spec = importlib.util.spec_from_file_location("group_checks", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_rows(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        return [{k: (v or "").strip() for k, v in row.items()} for row in csv.DictReader(handle)]


def dist(box: dict) -> float:
    return math.hypot(float(box["x"]), float(box["y"]))


def size_flags(box: dict, sizes: dict) -> str:
    """E3 theo Bang 4.3 ± 15% (giong luat R_SIZE), tra ve danh sach chieu vi pham."""
    limits = sizes.get(box["class"])
    if not limits:
        return ""
    bad = [name for name, value, (low, high) in zip(("l", "w", "h"),
           (float(box["l"]), float(box["w"]), float(box["h"])), limits)
           if not 0.85 * low <= value <= 1.15 * high]
    return ",".join(bad)


def geometry_stats(rows: list[dict], schedule: dict[str, list[str]], sizes: dict, bev_iou) -> dict:
    """Doan CSV-lai: lop, khoang cach, kich thuoc, lop Car/Truck, hop trung, thu tuc nhap du lieu."""
    out = {"boxes": len(rows), "frames": len({r["frame"] for r in rows}),
           "class": Counter(r["class"] for r in rows),
           "dist": Counter(("<=30m" if dist(r) <= 30 else "30-50m" if dist(r) <= 50 else ">50m")
                           for r in rows),
           "occluded": sum(r["occluded"] == "1" for r in rows),
           "bad_size": [], "bad_type": [], "dup": [], "outside": [], "dup_id": [], "far": []}
    for r in rows:
        box = {k: float(r[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")} | {"class": r["class"]}
        if r["frame"] not in schedule.get(r["lat"], []):
            out["outside"].append((r["lat"], r["frame"], r["id"]))
        if dist(r) > 50:
            out["far"].append((r["frame"], r["id"], round(dist(r), 1)))
        if bad := size_flags(box, sizes):
            out["bad_size"].append((r["frame"], r["id"], r["class"], bad))
        if r["class"] == "Car" and (box["l"] >= 5.6 or box["h"] >= 2.15):
            out["bad_type"].append((r["frame"], r["id"], "Car"))
    for (lat, frame), group in _by_frame(rows).items():
        for a, b in _pairs(group):
            if bev_iou({k: float(a[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")} | {"class": a["class"]},
                       {k: float(b[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")} | {"class": b["class"]}) > 0.30:
                out["dup"].append((lat, frame, a["id"], b["id"]))
    seen = Counter((r["lat"], r["frame"], r["id"]) for r in rows)
    out["dup_id"] = [k for k, n in seen.items() if n > 1]
    return out


def _by_frame(rows):
    out = defaultdict(list)
    for r in rows:
        out[(r["lat"], r["frame"])].append(r)
    return out


def _pairs(items):
    for i, a in enumerate(items):
        for b in items[i + 1:]:
            if a["class"] == b["class"]:
                yield a, b


def run_point_flags(parts: dict[str, Path], data_vf: Path, checks: Path) -> tuple[list[tuple], str]:
    """Chạy 10 luật của nhóm trên từng snapshot; trả về (cờ, danh_sách_tệp_đã_đo)."""
    flags = []
    for path in sorted(parts.values()):
        lat = path.stem.split("_")[1]
        for frame, box_id, code, rule in read_flags(path, data_vf, checks):
            flags.append((lat, frame, box_id, code, rule))
    return flags, ", ".join(p.name for p in sorted(parts.values()))


def read_flags(snapshot: Path, data_vf: Path, checks: Path):
    res = subprocess.run([sys.executable, "-X", "utf8", str(checks), str(snapshot),
                          "--data-vf", str(data_vf)], capture_output=True,
                         text=True, encoding="utf-8", errors="replace")
    if res.returncode:
        raise SystemExit(f"checks.py lỗi trên {snapshot.name}: {(res.stderr or res.stdout).strip()[-300:]}")
    yield from ((row["frame"], row["box_id"], row["ma_loi"], row["luat"])
                for row in csv.DictReader(res.stdout.splitlines()))


def rel(path: Path) -> str:
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def md_table(header, rows, align=None):
    align = align or ["---"] * len(header)
    return "\n".join(["| " + " | ".join(header) + " |", "| " + " | ".join(align) + " |"]
                     + ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows])


def command_line(data_vf: Path | None, snapshots: list[Path], note: str, checks: Path,
                 note_from_arg: bool) -> str:
    """Dòng lệnh chép nguyên văn để tái lập đúng các số trong tệp."""
    parts = ["python scripts/r0_stats.py"]
    if data_vf:
        parts.append(f"--data-vf {data_vf.as_posix()}")
    if snapshots:
        parts.append("--snapshots " + " ".join(rel(p) for p in snapshots))
    if rel(checks) != "ket-qua/checks.py":
        parts.append(f"--checks {rel(checks)}")
    if note_from_arg:
        parts.append(f'--note "{note}"')
    return " ".join(parts)


def build_markdown(stats: list[tuple[str, dict]], flags: list[tuple], source: str, data_vf: Path | None,
                   checks_path: Path, snapshot_names: list[str], frame_hash: str, note: str = "",
                   cmd: str = "python scripts/r0_stats.py", note_is_file: bool = False) -> str:
    parts = [lat for lat, _ in stats]
    total = sum(s["boxes"] for _, s in stats)
    cls, dist_bin = Counter(), Counter()
    for _, s in stats:
        cls.update(s["class"])
        dist_bin.update(s["dist"])
    by_code = Counter(f[3] for f in flags)
    by_part = defaultdict(Counter)
    per_box = Counter()
    for lat, frame, box_id, code, _rule in flags:
        by_part[lat][code] += 1
        per_box[(lat, frame, box_id)] += 1
    worst = Counter((lat, frame) for lat, frame, *_ in flags)
    first = lambda items, fmt: next((fmt(i) for _, s in stats for i in items(s)), "—")

    lines = [
        "# Số liệu đo từ snapshot · sinh tự động bằng `scripts/r0_stats.py`",
        "",
        f"Đo ngày {date.today().strftime('%d/%m/%Y')} từ {len(snapshot_names)} tệp"
        f" ({', '.join(snapshot_names)}) — {total} hộp. Chạy lại để cập nhật số:",
        "",
        "```bat",
        cmd,
        "```",
        "",
        "`--data-vf` là đường dẫn trên máy đã đo; máy khác thay bằng Data-VF đầy đủ 5 sequence."
        " Nếu thêm `--snapshots` thì chỉ số sẽ tính trên đúng bộ tệp đó.",
        "",
        (f"Ghi chú nguồn lấy từ `{rel(NOTE_DEFAULT)}` — sửa tệp đó rồi chạy lại lệnh trên." if note_is_file else ""),
        note,
        "Bản này là **nhãn gợi ý**, chưa phải nhãn đã kiểm chéo. Không dùng số ở đây thay số vòng 1,"
        " và không suy ra người làm kém từ cờ của pre-label.",
        "",
        "## Thành phần lô và độ phủ",
        "",
        md_table(["Phần", "Số hộp", "Frame có hộp", "≤ 30 m", "30–50 m", "occluded=1",
                  "Car", "Truck", "Bus", "Cyclist", "Pedestrian"],
                 [[lat, s["boxes"], s["frames"], s["dist"]["<=30m"], s["dist"]["30-50m"], s["occluded"],
                   s["class"]["Car"], s["class"]["Truck"], s["class"]["Bus"],
                   s["class"]["Cyclist"], s["class"]["Pedestrian"]] for lat, s in stats]
                 + [["**Tổng**", total, sum(s["frames"] for _, s in stats), dist_bin["<=30m"],
                     dist_bin["30-50m"], sum(s["occluded"] for _, s in stats), cls["Car"], cls["Truck"],
                     cls["Bus"], cls["Cyclist"], cls["Pedestrian"]]],
                 ["---"] + ["---:"] * 10),
        "",
        f"SHA256 danh sách frame trong `schedule.csv`: `{frame_hash}`",
        "",
        "## Cảnh báo nhập liệu (chỉ dùng CSV, không cần LiDAR)",
        "",
        md_table(["Kiểm tra", "Số ca", "Ca đầu tiên"],
                 [["Kích thước ngoài Bảng 4.3 ± 15% (E3)",
                   sum(len(s["bad_size"]) for _, s in stats),
                   first(lambda s: s["bad_size"], lambda r: f"{r[0]} #{r[1]} {r[2]} chiều {r[3]}")],
                  ["Car ≥ 5,6 m hoặc ≥ 2,15 m cao (E4)",
                   sum(len(s["bad_type"]) for _, s in stats),
                   first(lambda s: s["bad_type"], lambda r: f"{r[0]} #{r[1]}")],
                  ["Hai hộp cùng lớp chồng > 0,30 BEV-IoU (E9)",
                   sum(len(s["dup"]) for _, s in stats),
                   first(lambda s: s["dup"], lambda r: f"{r[0]} {r[1]} #{r[2]}#{r[3]}")],
                  ["ID trùng trong một phần việc", sum(len(s["dup_id"]) for _, s in stats),
                   first(lambda s: s["dup_id"], lambda r: f"{r[0]} {r[1]} #{r[2]}")],
                  ["Tâm hộp ngoài 50 m", sum(len(s["far"]) for _, s in stats),
                   first(lambda s: s["far"], lambda r: f"{r[0]} #{r[1]} = {r[2]} m")],
                  ["Frame không thuộc phần việc trong lịch", sum(len(s["outside"]) for _, s in stats),
                   first(lambda s: s["outside"], lambda r: f"{r[0]} {r[1]} #{r[2]}")]],
                 ["---", "---:", "---"]),
        "",
        "## Cờ của `ket-qua/checks.py` (10 luật)",
        "",
        (f"Nguồn point cloud: `{data_vf.as_posix()}` · đo trên {source}. Luật cần LiDAR:"
         " R_DAY, R_PTS, R_GHOST, R_AXIS, R_REVERSE, R_CENTER, R_OCCL.") if data_vf else
        "Chưa chạy nhóm luật cần point cloud (E1 E2 E6 E7 E8) — thêm `--data-vf <Data-VF>` để có đủ 10 luật.",
        "",
        md_table(["Mã lỗi"] + parts + ["Tổng"],
                 [[code] + [by_part[lat][code] for lat in parts] + [by_code[code]]
                  for code in sorted(set(by_code) | set(CODES if data_vf else ()))]
                 or [["(chưa đo — chạy với --data-vf)"] + ["—"] * (len(parts) + 1)],
                 ["---"] + ["---:"] * (len(parts) + 1)),
        "",
    ]
    if flags:
        flagged = len(per_box)
        lines += [
            f"- Tổng cờ **{len(flags)}** / {total} hộp = {len(flags) / total:.2f} cờ/hộp;"
            f" {flagged} hộp có ≥ 1 cờ ({100 * flagged / total:.0f}%),"
            f" {sum(1 for n in per_box.values() if n >= 2)} hộp có ≥ 2 cờ — danh sách ưu tiên kiểm trước.",
            f"- Luật không gắn cờ nào: {', '.join(sorted({'E1', 'E2', 'E3', 'E4', 'E6', 'E7', 'E8', 'E9'} - set(by_code))) or 'không'}."
            " Cờ 0 chỉ nghĩa là luật không bắt được trên bản này, không chứng minh lô sạch.",
            "",
            "Năm vị trí nhiều cờ nhất (đề xuất đưa vào khung mẫu khó):",
            "",
            md_table(["Phần", "Frame", "Số cờ"], [[lat, frame, n] for (lat, frame), n in worst.most_common(5)],
                     ["---", "---", "---:"]),
            "",
            "Số hộp theo số cờ nhận được:",
            "",
            md_table(["Phần", "0 cờ", "1 cờ", "2 cờ", "≥ 3 cờ"],
                     [[lat, s["boxes"] - sum(1 for k in per_box if k[0] == lat),
                       sum(1 for k, v in per_box.items() if k[0] == lat and v == 1),
                       sum(1 for k, v in per_box.items() if k[0] == lat and v == 2),
                       sum(1 for k, v in per_box.items() if k[0] == lat and v >= 3)]
                      for lat, s in stats],
                     ["---"] + ["---:"] * 4),
        ]
    lines += [
        "",
        "## Giới hạn",
        "",
        "- Cờ là **lý do kiểm lại** bằng camera và 4 view, không phải lỗi đã xác minh. Số lỗi thật"
        " của lô chỉ đến từ `audit_log_r1.csv`, `audit_log_r2.csv`, `qc5.csv`.",
        "- `occluded=1` bằng 0 chỉ nói bản này không có thuộc tính che khuất, không nói vật không bị che.",
        "- ID ở r0 dạng `p1…` do `day24_setup.py` đặt khi nạp JSON; snapshot xuất từ CVAT dùng ID số thật."
        " Audit phải dùng ID của snapshot mà người kiểm nhận.",
        f"- Luật nạp từ `{rel(checks_path)}`; đổi ngưỡng thì chạy lại lệnh ở đầu tệp"
        " để số khớp bản đang dùng.",
        "",
    ]
    return "\n".join(lines)


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__,
                                    formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--snapshots", nargs="*", type=Path,
                        help="Mặc định ket-qua/snapshots/r0_L*.csv")
    parser.add_argument("--schedule", type=Path, default=Path("ket-qua/schedule.csv"))
    parser.add_argument("--checks", type=Path, default=Path("ket-qua/checks.py"))
    parser.add_argument("--data-vf", type=Path, help="Data-VF đầy đủ sequence để chạy luật cần LiDAR")
    parser.add_argument("--out", type=Path, default=Path("ket-qua/SO-LIEU-R0.md"))
    parser.add_argument("--flags-out", type=Path, default=Path("ket-qua/flags_r0.csv"))
    parser.add_argument("--note", help="Câu nguồn hiển thị ở đầu tệp (chép nguyên văn vào lịch chạy)")
    parser.add_argument("--note-file", type=Path, help="Mặc định đọc ket-qua/r0_nguon.md nếu tồn tại")
    parser.add_argument("--no-write", action="store_true", help="Chỉ in ra stdout")
    args = parser.parse_args(argv)
    resolve = lambda p: p if p and p.is_absolute() else ROOT / p if p else None
    args.schedule, args.checks, args.out = resolve(args.schedule), resolve(args.checks), resolve(args.out)
    args.data_vf, args.flags_out = resolve(args.data_vf), resolve(args.flags_out)

    with args.schedule.open(newline="", encoding="utf-8-sig") as handle:
        schedule = {row["lat"]: row["frames"].split() for row in csv.DictReader(handle)
                    if row.get("frames")}
    paths = [resolve(p) for p in args.snapshots] if args.snapshots else sorted(
        (args.out.parent / "snapshots").glob("r0_L[1-5].csv"))
    paths = [p for p in paths if p.is_file()]
    if not paths:
        raise SystemExit(f"Không tìm thấy snapshot nào. Chạy scripts/day24_setup.py trước.")

    checks = load_group_checks(args.checks)
    sizes = getattr(checks, "SIZES", {}) if checks else {}
    bev_iou = getattr(checks, "bev_iou", lambda a, b: 0.0) if checks else (lambda a, b: 0.0)
    stats, rows_by_part = [], {}
    for path in paths:
        lat = path.stem.split("_")[1]
        rows = [dict(r, lat=lat) for r in read_rows(path)]
        for r in rows:
            r.setdefault("lat", lat)
        stats.append((lat, geometry_stats(rows, schedule, sizes, bev_iou)))
        rows_by_part[lat] = path
    flags, source = ([], "")
    if args.data_vf:
        if not args.data_vf.is_dir():
            raise SystemExit(f"--data-vf {args.data_vf} không tồn tại")
        flags, source = run_point_flags(rows_by_part, args.data_vf, args.checks)
        if not args.no_write:
            args.flags_out.parent.mkdir(parents=True, exist_ok=True)
            with args.flags_out.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle, lineterminator="\n")
                writer.writerow(("lat", "frame", "box_id", "ma_loi", "luat"))
                writer.writerows(sorted(flags))
    note_path = resolve(args.note_file) if args.note_file else NOTE_DEFAULT
    note = args.note if args.note is not None else (
        note_path.read_text(encoding="utf-8-sig").strip() if note_path.is_file() else "")
    order = "\n".join(f for row in schedule.values() for f in row) + "\n"
    frame_hash = hashlib.sha256(order.encode()).hexdigest()
    cmd = command_line(args.data_vf, paths if args.snapshots else [], note, args.checks,
                       args.note is not None)
    text = build_markdown(stats, flags, source or "", args.data_vf, args.checks,
                          [p.name for p in paths], frame_hash, note, cmd, args.note is None and bool(note))
    if args.no_write:
        sys.stdout.write(text)
    else:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(f"Đã ghi {rel(args.out)}"
              + (f" và {rel(args.flags_out)} ({len(flags)} cờ)" if flags else ""))
    print(f"Tóm tắt: {sum(s['boxes'] for _, s in stats)} hộp"
          + (f" · {len(flags)} cờ" if flags else " · chưa chạy luật cần LiDAR"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
