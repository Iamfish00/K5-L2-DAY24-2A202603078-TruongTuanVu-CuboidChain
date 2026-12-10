"""Chia frame cho cả nhóm và nạp pre-label vào CVAT local — một lệnh duy nhất, đọc thẳng Data-VF.

    python scripts/day24_setup.py --data-vf Data --host http://localhost:8080 --user TEN_DANG_NHAP

Mặc định 5 thành viên × 6 frame = 30 frame, bốc đều theo thứ tự time stamp của Data-VF
(không trùng nhau, không cần danh sách tay). Nếu coach đã cấp danh sách frame thì thêm
`--frames-file local/frames.txt` để dùng đúng danh sách đó, script chỉ chia và nạp.

Script làm bốn việc và in bảng kết quả:
  1. ghi local/frames.txt + ket-qua/schedule.csv + ket-qua/schedule_r2.csv (qua scripts/session.py)
  2. đóng gói ZIP 3D (BIN -> PCD, kèm ảnh camera) cho từng phần việc vào local/bundles/
  3. tạo task DAY24-<NHOM>-L<n> trên CVAT local và nạp pre-label từ local/pp_L<n>.json ( output Day 14)
  4. xuất ket-qua/snapshots/r0_L<n>.csv

Mật khẩu chỉ đọc từ biến môi trường CVAT_PASSWORD hoặc prompt getpass, không ghi ra đĩa.
Chạy thử không chạm CVAT:  python scripts/day24_setup.py --data-vf Data --plan-only

Đã có pre-label từ Day 14 (JSON frame→boxes) thì ghi lịch + r0 ngay, chưa cần CVAT:

    python scripts/day24_setup.py --data-vf <Data-VF> --frames-file local/frames.txt --prelabel local/pp_all.json --r0-only

Rồi tạo task + nạp đúng bộ frame đó vàep CVAT:

    python scripts/day24_setup.py --data-vf <Data-VF> --frames-file local/frames.txt --prelabel local/pp_all.json
"""

from __future__ import annotations

import argparse
import csv
import getpass
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

def _repo_root() -> Path:
    """Tim goc repo gan nhat co ca ket-qua/ va scripts/ (de chay duoc tu local/dung-cu)."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "ket-qua").is_dir() and (parent / "scripts").is_dir():
            return parent
    return Path(__file__).resolve().parents[1]

ROOT = _repo_root()
CLASSES = ("Car", "Truck", "Bus", "Cyclist", "Pedestrian")
COLORS = {"Car": "#ff1744", "Truck": "#ff9100", "Bus": "#ffea00", "Cyclist": "#00e676",
          "Pedestrian": "#2979ff"}
CAMERAS = ("cam01", "cam03", "cam05", "cam06", "cam07", "cam08", "cam09")
SNAPSHOT_FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")


def at(path: Path) -> Path:
    """Duong dan tuong doi tinh tu goc repo, de chay duo lenh tu bat ky thu muc nao."""
    return path if path.is_absolute() else ROOT / path


# --------------------------------------------------------------- Data-VF

def scan_frames(data: Path) -> list[dict]:
    """Mọi frame có BIN LiDAR và ít nhất một ảnh camera, theo thứ tự (sequence, index)."""
    out = []
    for folder in sorted(Path(data).glob("sequence_*")):
        match = re.fullmatch(r"sequence_(\d+)", folder.name)
        if match is None:
            continue
        seq = int(match.group(1))
        for index, bin_path in enumerate(sorted((folder / "lidar").glob("*.bin"))):
            stamp = bin_path.stem
            cams = [folder / "cameras" / cam / f"{stamp}.jpg" for cam in CAMERAS]
            cams = [p for p in cams if p.is_file()]
            if cams:
                out.append({"name": f"s{seq:02d}f{index:02d}", "seq": seq, "index": index,
                            "lidar": bin_path, "cameras": cams})
    if not out:
        raise SystemExit(f"Không thấy sequence_XX/lidar/*.bin + cameras trong {data}. Kiểm đường dẫn Data-VF.")
    return out


def chunk_frames(frames: list[dict], parts: int, per: int) -> list[list[dict]]:
    """Theo đúng thứ tự coach giao: 6 frame liên tiếp một phần việc."""
    if len(frames) < parts * per:
        raise SystemExit(f"{args_hint(frames, parts, per)}")
    return [frames[i * per:(i + 1) * per] for i in range(parts)]


def args_hint(frames, parts, per):
    return (f"Cần {parts} × {per} = {parts * per} frame có LiDAR+camera, danh sách chỉ còn "
            f"{len(frames)}. Bổ sung frames-file hoặc giảm --per.")


def split_frames(frames: list[dict], parts: int, per: int) -> list[list[dict]]:
    """Tự bốc: lấy đều theo bước nhảy cố định để mỗi phần việc có frame rải cả sequence."""
    need = parts * per
    if len(frames) < need:
        raise SystemExit(f"Cần {need} frame có LiDAR+camera, Data-VF chỉ có {len(frames)}. "
                         f"Giảm --per, thêm sequence, hoặc dùng --frames-file.")
    step = len(frames) / need
    picked = [frames[int(i * step)] for i in range(need)]
    if len({f["name"] for f in picked}) != need:
        raise SystemExit("Bốc frame bị trùng, kiểm tra --per và độ dài Data-VF.")
    return [picked[i * per:(i + 1) * per] for i in range(parts)]


def bin_to_pcd(path: Path) -> bytes:
    """VF .bin (float32 x y z intensity) -> PCD binary x y z rgb (đỏ = sáng hơn)."""
    pts = np.fromfile(path, dtype="<f4").reshape(-1, 4)
    if not len(pts):
        raise SystemExit(f"{path}: rỗng")
    gray = np.where(pts[:, 3] <= 0, 40.0, 40 + 215 * np.minimum(1.0, np.log1p(pts[:, 3]) / math.log(51.0)))
    rgb = ((gray.astype(np.uint32) << 16) | (gray.astype(np.uint32) << 8) | gray.astype(np.uint32))
    field = np.zeros(len(pts), dtype=np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("rgb", "<u4")]))
    field["x"], field["y"], field["z"], field["rgb"] = pts[:, 0], pts[:, 1], pts[:, 2], rgb
    header = (
        "# .PCD v0.7 - Point Cloud Data file format\nVERSION 0.7\nFIELDS x y z rgb\n"
        "SIZE 4 4 4 4\nTYPE F F F U\nCOUNT 1 1 1 1\n"
        f"WIDTH {len(pts)}\nHEIGHT 1\nVIEWPOINT 0 0 0 1 0 0 0\nPOINTS {len(pts)}\nDATA binary\n"
    ).encode("ascii")
    return header + field.tobytes()


def build_bundle(part_frames: list[dict], out_zip: Path) -> int:
    out_zip.parent.mkdir(parents=True, exist_ok=True)
    points = 0
    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_STORED) as zipf:
        for frame in part_frames:
            pcd = bin_to_pcd(frame["lidar"])
            points += len(pcd) // 16
            zipf.writestr(f"pointcloud/{frame['name']}.pcd", pcd)
            for cam in frame["cameras"]:
                zipf.write(cam, f"related_images/{frame['name']}_pcd/{cam.parent.name}.jpg")
    return points


# --------------------------------------------------------------- pre-label

def read_prelabel(path: Path, min_score: float) -> dict[str, list[dict]]:
    """Nhận JSON của pp_prelabel.py (Day 14) hoặc snapshot CSV đã có cột Bảng A."""
    rows = {}
    if path.suffix == ".csv":
        with path.open(newline="", encoding="utf-8-sig") as handle:
            for r in csv.DictReader(handle):
                rows.setdefault(r["frame"], []).append(
                    {"label": r["class"], "x": float(r["x"]), "y": float(r["y"]), "z": float(r["z"]),
                     "length": float(r["l"]), "width": float(r["w"]), "height": float(r["h"]),
                     "yaw": float(r["yaw"]), "score": 1.0, "occluded": int(r["occluded"])})
        return rows
    doc = json.loads(path.read_text(encoding="utf-8-sig"))
    for frame, boxes in sorted(doc.get("frames", {}).items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise SystemExit(f"{path}: tên frame {frame!r} không đúng dạng sSSfII")
        keep = []
        for n, b in enumerate(boxes, 1):
            if b.get("label") not in CLASSES or float(b.get("score", 1.0)) < min_score:
                continue
            keep.append({"label": b["label"], "x": b["x"], "y": b["y"], "z": b["z"],
                         "length": b["length"], "width": b["width"], "height": b["height"],
                         "yaw": float(b["yaw"]), "score": float(b.get("score", 1.0)),
                         "occluded": int(b.get("attributes", {}).get("occluded", 0))})
        rows[frame] = keep
    return rows


def load_merged(paths, min_score: float) -> dict[str, list[dict]]:
    """Gộp nhiều tệp pre-label (JSON Day 14 hoặc CSV Bảng A) thành một bản đồ frame → hộp."""
    merged: dict[str, list[dict]] = {}
    for path in paths:
        for frame, rows in read_prelabel(path, min_score).items():
            merged.setdefault(frame, []).extend(rows)
    return merged


def write_r0(out: Path, frame_names: list[str], boxes: dict[str, list[dict]]) -> int:
    """Ghi r0_L<n>.csv đúng 11 cột snapshot, id đặt lại p1… theo từng frame như prelabel.py to-csv."""
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for frame in sorted(frame_names):
        for n, b in enumerate(boxes.get(frame, []), 1):
            rows.append((frame, f"p{n}", b["label"], round(float(b["x"]), 4), round(float(b["y"]), 4),
                         round(float(b["z"]), 4), round(float(b["length"]), 4), round(float(b["width"]), 4),
                         round(float(b["height"]), 4), round(float(b["yaw"]) % math.tau, 6),
                         int(b.get("occluded") or 0)))
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(SNAPSHOT_FIELDS)
        writer.writerows(rows)
    return len(rows)


def cuboid_points(box: dict) -> list[float]:
    """16 số CVAT cần: x y z rx ry rz l w h + 7 số 0. yaw đã là radian."""
    return [float(box["x"]), float(box["y"]), float(box["z"]), 0.0, 0.0, float(box["yaw"]),
            float(box["length"]), float(box["width"]), float(box["height"])] + [0.0] * 7


# ------------------------------------------------------------------ CVAT

def connect(host: str, user: str | None):
    try:
        from cvat_sdk import make_client
    except ImportError:
        raise SystemExit("Thiếu cvat-sdk. Chạy: python -m pip install -r requirements.txt \"cvat-sdk==2.83.*\"")
    user = user or os.environ.get("CVAT_USER") or input("Tên đăng nhập CVAT: ").strip()
    secret = os.environ.get("CVAT_PASSWORD") or getpass.getpass(f"Mật khẩu CVAT cho {user}@{host}: ")
    if not user or not secret:
        raise SystemExit("Tên đăng nhập hoặc mật khẩu rỗng.")
    return make_client(host, credentials=(user, secret))


def ensure_task(client, name: str, bundle: Path, segment: int, replace: bool, want: list[str]):
    from cvat_sdk.core.proxies.tasks import ResourceType

    for task in list(client.tasks.list()):
        if task.name == name:
            if replace:
                task.delete()
                break
            task = client.tasks.retrieve(task.id)
            validate_task_frames(task, want)
            return task, "đã có"
    spec = {"name": name, "segment_size": segment,
            "labels": [{"name": c, "type": "cuboid", "color": COLORS[c]} for c in CLASSES]}
    task = client.tasks.create_from_data(
        spec=spec, resource_type=ResourceType.LOCAL, resources=[str(bundle)],
        data_params={"image_quality": 70, "sorting_method": "lexicographical"})
    return task, "mới tạo"


def task_frames(task) -> list[str]:
    return [Path(f.name).stem.removesuffix("_pcd") for f in task.get_meta().frames]


def validate_task_frames(task, want):
    actual = task_frames(task)
    if sorted(actual) != sorted(want):
        raise SystemExit(f"Task {task.name} có frame {sorted(actual)} lệch với phần việc {sorted(want)}. "
                         "Giữ nguyên task; kiểm tra ID và sao lưu nhãn trước khi quyết định tạo lại.")


def push_shapes(task, want: list[str], boxes: dict[str, list[dict]]):
    from cvat_sdk import models

    validate_task_frames(task, want)
    ann = task.get_annotations()
    if ann.tracks or ann.tags:
        raise SystemExit(f"Task {task.name}: Day 24 chỉ dùng cuboid Shape, không dùng Track/Tag.")
    if ann.shapes:
        return "task đã có nhãn -> bỏ nạp, giữ nguyên"
    labels = {label.name: label.id for label in task.get_labels()}
    position = {name: i for i, name in enumerate(task_frames(task))}
    if sorted(position) != sorted(want):
        raise SystemExit(f"Task {task.name} có frame {sorted(position)} lệch với phần việc {sorted(want)}. "
                         f"Dùng --replace để tạo lại.")
    shapes = [models.LabeledShapeRequest(type="cuboid", frame=position[frame],
                                         label_id=labels[box["label"]],
                                         occluded=bool(box.get("occluded")), points=cuboid_points(box))
              for frame, rows in boxes.items() for box in rows if frame in position]
    if shapes:
        task.update_annotations(models.PatchedLabeledDataRequest(shapes=shapes))
    return f"nạp {len(shapes)} cuboid"


def export_r0(task, out: Path) -> int:
    """Snapshot r0 = bản pre-label chưa ai sửa, cùng cột và cách sắp với scripts/export_snapshot.py.

    Trả về -1 nếu tệp đã có từ trước, -2 nếu task chưa có hộp nào (không ghi r0 rỗng).
    """
    if out.exists():
        return -1
    labels = {label.id: label.name for label in task.get_labels()}
    frames = task_frames(task)
    rows = []
    for shape in task.get_annotations().shapes:
        if shape.type.value != "cuboid" or len(shape.points) != 16 or not 0 <= shape.frame < len(frames):
            continue
        x, y, z, _rx, _ry, yaw, length, width, height = shape.points[:9]
        rows.append((frames[shape.frame], shape.id, labels[shape.label_id], x, y, z, length, width,
                     height, yaw % math.tau, int(bool(shape.occluded))))
    if not rows:
        return -2
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(SNAPSHOT_FIELDS)
        writer.writerows(sorted(rows))
    return len(rows)


# ------------------------------------------------------------------ main

def write_schedule(frames_txt: Path, members: list[str], out_dir: Path) -> str:
    """Chạy scripts/session.py cho hai vòng và lấy SHA256 danh sách frame để ghi vào session.md.

    Child ép `-X utf8` vì session.py in tiếng Việt ra stderr; nếu không, trên Windows
    (cmd, codepage cũ) pipe về là byte cp1252 và giải mã UTF-8Strict sẽ vỡ.
    """
    sha = ""
    for rnd, name in ((1, "schedule.csv"), (2, "schedule_r2.csv")):
        cmd = [sys.executable, "-X", "utf8", str(ROOT / "scripts/session.py"), str(frames_txt),
               *members, "--out", str(out_dir / name)]
        if rnd == 2:
            cmd += ["--round", "2"]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        errors = res.stderr or ""
        if res.returncode:
            raise SystemExit(f"session.py lỗi: {(errors.strip() or f'mã lỗi {res.returncode}')}")
        match = re.search(r"\b[0-9a-f]{64}\b", errors)
        if match:
            sha = match.group(0)
    if not sha:                                   # session.py đổi câu in vẫn còn dấu vết để đối chiếu
        payload = "\n".join(frames_txt.read_text(encoding="utf-8-sig").split()) + "\n"
        sha = hashlib.sha256(payload.encode()).hexdigest()
    return sha


def cvat_exceptions():
    """Kiểu lỗi mạng/HTTP mà cvat-sdk có thể ném ra khi host chưa sẵn sàng hoặc sai đăng nhập."""
    from cvat_sdk.api_client.exceptions import ApiException
    from urllib3.exceptions import HTTPError

    return (ApiException, HTTPError, OSError)


def cvat_stop(exc) -> SystemExit:
    """Rút message ngắn gọn từ lỗi CVAT: mã HTTP + lý do, không dump hết headers."""
    status = getattr(exc, "status", None)
    reason = (getattr(exc, "reason", None) or "").strip()
    body = getattr(exc, "body", None)
    if hasattr(body, "read"):
        try:
            body = body.read()
        except Exception:
            body = None
    text = " ".join(part for part in (f"HTTP {status}" if status else type(exc).__name__, reason,
                                      str(body)[:220] if body else "") if part)
    if status in {400, 401, 403} or "credentials" in text.lower():
        hint = "Sai tên đăng nhập hoặc mật khẩu CVAT. Đăng nhập thử trên http://localhost:8080 trước."
    elif status is None:
        hint = "CVAT local chưa bật hoặc sai cổng. Kiểm tra docker compose ps và địa chỉ --host."
    else:
        hint = "CVAT trả lỗi khi tạo task/nạp nhãn. Xem http://localhost:8080 rồi chạy lại."
    return SystemExit(f"CVAT lỗi: {text}\n→ {hint}")


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-vf", type=Path, default=Path("Data"), help="Thư mục Data-VF đã giải nén")
    parser.add_argument("--members", nargs="+", default=["Vu", "Hien", "Tung", "Phat", "Huy"],
                        help="Bí danh theo đúng thứ tự phần việc L1…L5")
    parser.add_argument("--per", type=int, default=6, help="Số frame mỗi phần việc")
    parser.add_argument("--group", default="TTV", help="Mã nhóm trong tên task DAY24-<GROUP>-L<n>")
    parser.add_argument("--frames-file", type=Path, help="Dùng danh sách frame có sẵn (thay vì tự bốc)")
    parser.add_argument("--host", default="http://localhost:8080")
    parser.add_argument("--user", help="Tên đăng nhập CVAT (bỏ trống sẽ được hỏi)")
    parser.add_argument("--prelabel-dir", type=Path, default=Path("local"),
                        help="Nơi quét pp_L<n>.json / pre_L<n>.csv (đặt trước khi có Day 14 output)")
    parser.add_argument("--prelabel", help="Tệp pre-label gộp, ví dụ local/pp_all.json (JSON frame→boxes hoặc CSV Bảng A)")
    parser.add_argument("--r0-only", action="store_true",
                        help="Chỉ ghi lịch + r0_L<n>.csv từ pre-label đã có, không đóng ZIP, không chạm CVAT")
    parser.add_argument("--bundle-dir", type=Path, default=Path("local/bundles"))
    parser.add_argument("--snapshots", type=Path, default=Path("ket-qua/snapshots"))
    parser.add_argument("--schedule-dir", type=Path, default=Path("ket-qua"),
                        help="Nơi ghi schedule.csv và schedule_r2.csv")
    parser.add_argument("--min-score", type=float, default=0.0)
    parser.add_argument("--replace", action="store_true", help="Xoá task trùng tên rồi tạo lại (mất nhãn)")
    parser.add_argument("--plan-only", action="store_true", help="Chỉ chia frame, đóng gói và ghi lịch tạm, không đụng CVAT")
    args = parser.parse_args(argv)
    args.data_vf, args.frames_file = at(args.data_vf), at(args.frames_file) if args.frames_file else None
    args.prelabel_dir, args.bundle_dir, args.snapshots = (at(args.prelabel_dir), at(args.bundle_dir),
                                                          at(args.snapshots))

    pool = scan_frames(args.data_vf)
    if args.frames_file:
        wanted = args.frames_file.read_text(encoding="utf-8-sig").split()
        by_name = {f["name"]: f for f in pool}
        missing = [n for n in wanted if n not in by_name]
        if missing:
            raise SystemExit(f"{args.frames_file} có mã không có trong {args.data_vf}: {', '.join(missing)}")
        parts = chunk_frames([by_name[n] for n in wanted], len(args.members), args.per)
        pool = [f for part in parts for f in part]
    else:
        parts = split_frames(pool, len(args.members), args.per)

    if args.plan_only and str(args.schedule_dir) == "ket-qua":
        args.schedule_dir = Path("local")
        print("(--plan-only) lịch tạm ghi vào local/, không chạm CVAT")
    out_dir = at(args.schedule_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    frames_txt = ROOT / "local" / "frames.txt"
    frames_txt.parent.mkdir(exist_ok=True)
    frames_txt.write_text("\n".join(f["name"] for part in parts for f in part) + "\n", encoding="utf-8")
    sha = write_schedule(frames_txt, args.members, out_dir)

    print(f"Data-VF: {args.data_vf} — {len(pool)} frame dùng được")
    print(f"Lịch: {out_dir / 'schedule.csv'} · {out_dir / 'schedule_r2.csv'} · SHA256 {sha or '-'}")
    plan = []
    sources = ([at(Path(p.strip())) for p in args.prelabel.split(",") if p.strip()]
               if args.prelabel else
               [p for p in sorted(args.prelabel_dir.glob("pp_L*.json"))
                + sorted(args.prelabel_dir.glob("pre_L*.csv")) if p.is_file()])
    missing_src = [p.name for p in sources if not p.is_file()]
    if missing_src:
        raise SystemExit(f"Không đọc được tệp pre-label: {', '.join(missing_src)}")
    merged = load_merged(sources, args.min_score)
    label_name = ", ".join(p.name for p in sources) or "-"
    print(f"Pre-label: {label_name} — {sum(map(len, merged.values()))} hộp trên {len(merged)} frame")

    plan = []
    for i, part in enumerate(parts, 1):
        names = [f["name"] for f in part]
        item = {"lat": f"L{i}", "member": args.members[i - 1], "task": f"DAY24-{args.group.upper()}-L{i}",
                "frames": names, "pre": label_name,
                "boxes": {n: merged[n] for n in names if merged.get(n)}}
        if args.r0_only:
            item["r0"] = write_r0(args.snapshots / f"r0_{item['lat']}.csv", names, item["boxes"])
        else:
            bundle = args.bundle_dir / f"{item['task']}.zip"
            item["bundle"], item["points"] = bundle, build_bundle(part, bundle)
        plan.append(item)

    if args.r0_only:
        for item in plan:
            print(f"  {item['lat']} {item['member']:6s} r0_{item['lat']}.csv = {item['r0']} hộp · "
                  f"frame {' '.join(item['frames'])}")
        print("Đã ghi lịch + r0 từ pre-label, không đụng CVAT. Chạy lại bỏ --r0-only để tạo task.")
        return 0

    if args.plan_only:
        for item in plan:
            print(f"  {item['lat']} {item['member']:6s} {item['task']}: {' '.join(item['frames'])} · "
                  f"zip {item['bundle'].name} {item['points']:,} điểm · pre-label {item['pre']} "
                  f"= {sum(map(len, item['boxes'].values()))} hộp")
        print("Sẵn sàng. Bỏ --plan-only để tạo task và nạp thật vào CVAT.")
        return 0

    try:
        client = connect(args.host, args.user)
    except cvat_exceptions() as exc:
        raise cvat_stop(exc) from None
    print("\n| Phần | Người | Task | Frame | Pre-label | Kết quả |")
    print("| --- | --- | --- | --- | --- | --- |")
    recorded = []
    try:
        for item in plan:
            try:
                task, status = ensure_task(client, item["task"], item["bundle"], args.per, args.replace, item["frames"])
                note = (push_shapes(task, item["frames"], item["boxes"]) if item["boxes"]
                        else "task rỗng, chưa có pre-label")
                count = export_r0(task, args.snapshots / f"r0_{item['lat']}.csv")
            except cvat_exceptions() as exc:
                raise cvat_stop(exc) from None
            snap = (f"r0_{item['lat']}.csv = {count} hộp" if count > 0
                    else "r0 đã có từ trước, giữ nguyên" if count == -1 else "task chưa có hộp, bỏ r0")
            print(f"| {item['lat']} | {item['member']} | #{task.id} {item['task']} | {' '.join(item['frames'])} | "
                  f"{item['pre']} | {status}; {note}; {snap} |", flush=True)
            recorded.append((item["lat"], task.id, item["task"], " ".join(item["frames"])))
    finally:
        client.close()
    ids_path = ROOT / "local" / "task_ids.csv"
    ids_path.parent.mkdir(parents=True, exist_ok=True)
    with ids_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("lat", "task_id", "task_name", "frames"))
        writer.writerows(recorded)
    print(f"\nĐã ghi task ID vào {ids_path} — dùng: "
          f"python scripts/snapshot_all.py --round 1 --stage T --tasks-file {ids_path.relative_to(ROOT)}")
    print(f"\nMở {args.host} kiểm tra {len(plan)} task, rồi chạy: python -m labkit --checkpoint round-1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
