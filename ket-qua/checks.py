"""Cổng QC của nhóm Vũ · Day 24: gắn cờ cuboid từ point cloud VF và snapshot CSV.

Nguồn: `scripts/checks_starter.py` (3 luật mẫu) + 7 luật nhóm viết thêm → 10 luật.
Mỗi luật `rule_*` trả về danh sách mã lỗi theo `ket-qua/guideline_v0.md`.
Ngưỡng dưới đây khớp Rule ID R-TTV-01…R-TTV-09; đổi ngưỡng thì sửa guideline trước.

Chạy (Data-VF trên máy này là thư mục `Data/`):

    python ket-qua/checks.py ket-qua/snapshots/r1_L1_T.csv --data-vf Data --out local/flags.csv
    python scripts/script_eval.py ket-qua/checks.py ket-qua/audit_log_r1.csv --snapshots ket-qua/snapshots --schedule ket-qua/schedule.csv --data-vf Data --round 1 --flags-out ket-qua/flags_eval_r1.csv --out ket-qua/script_eval_r1.json

Cờ là lý do kiểm lại bằng camera và 4 view, không phải phán quyết tự động.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
GROUND_GAP_MAX = 0.30          # R-TTV-01, mét (E2)
CENTER_OFF_MAX = 0.30          # R-TTV-05, mét (E7)
AXIS_SKEW_MAX = math.radians(45)   # R-TTV-04a (E1 lệch hướng)
REVERSE_MAX = math.radians(90)     # R-TTV-04b (E1 ngược đầu)
PEER_AGREE_MAX = math.radians(25)  # R-TTV-04b: cụm bạn phải đã thuận chiều
DUP_IOU_MAX = 0.30               # R-TTV-09 (E9 trùng hộp)
CAR_L_OVER, CAR_H_OVER = 5.6, 2.15  # R-TTV-07 (E4 ranh giới Car/Truck)
MIN_PTS = 5                      # R-TTV-03, R-TTV-06 (E6)
MIN_PTS_AXIS, MIN_PTS_CENTER = 15, 8
ELONGATION_MIN = 2.0             # R-TTV-04a: cụm điểm phải đủ dài mới suy được trục


class Context:
    def __init__(self, points, boxes):
        self.points = points
        self.boxes = boxes
        # Mat bang chung cua ca frame (percentil 2 theo truc z), lam moc khi vanh dai quanh hop bi nhieu.
        self.frame_ground = float(np.percentile(points[:, 2], 2)) if len(points) else None

    def footprint(self, box):
        dx = self.points[:, 0] - box["x"]
        dy = self.points[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in_box(self, box, grow=0.0):
        u, v = self.footprint(box)
        z = self.points[:, 2]
        return self.points[(u <= box["l"] / 2 + grow) & (v <= box["w"] / 2 + grow)
                           & (abs(z - box["z"]) <= box["h"] / 2 + grow)]

    def blob(self, box):
        """Điểm trong vùng tròn quanh tâm hộp, cắt bỏ mặt đường: không phụ thuộc yaw nên soi được hướng hộp."""
        dx = self.points[:, 0] - box["x"]
        dy = self.points[:, 1] - box["y"]
        r = max(box["l"], box["w"]) / 2
        near = (dx * dx + dy * dy) <= r * r
        z = self.points[:, 2]
        return self.points[near & (z >= box["z"] - box["h"] / 2 + 0.2)
                           & (z <= box["z"] + box["h"] / 2 + 0.4)]

    def ground_z(self, box, keep=0.5):
        """Mặt đường sát hộp: percentil 5 của điểm trong vành đai 4 m, chỉnh về mặt bằng frame khi vành nhiễu.

        Đo trên Data-VF (`Data/`, ba frame s05f00/s05f20/s05f40, 600 vị trí ngẫu nhiên): vành đai tự
        nó lệch trung bình +0,16 m và 28% vị trí lệch > 0,3 m so với mặt bằng frame, nên luật R_DAY
        dễ báo nhầm E2 ở vỉa hè và dải cây. Giữ ước lượng cục bộ khi còn gần mặt bằng, ngược lại fallback
        về mặt bằng chung của frame (và vẫn đo được ở nơi vành đai thưa).
        """
        u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = self.points[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        local = None
        if len(z) >= 12:
            estimate = float(np.percentile(z, 5))
            if np.count_nonzero((z >= estimate - 0.1) & (z <= estimate + 0.15)) >= 12:
                local = estimate
        if local is None:
            return self.frame_ground
        if self.frame_ground is not None and abs(local - self.frame_ground) > keep:
            return self.frame_ground
        return local

    def size_range(self, cls):
        return tuple((low * 0.85, high * 1.15) for low, high in SIZES[cls])

    def neighbors(self, box, radius):
        return [other for other in self.boxes if other["id"] != box["id"]
                and math.hypot(other["x"] - box["x"], other["y"] - box["y"]) <= radius]

    def same_class(self, box, radius):
        return [o for o in self.neighbors(box, radius) if o["cls"] == box["cls"]]


def corners2d(box):
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    return [(box["x"] + c * u - s * v, box["y"] + s * u + c * v)
            for u, v in ((box["l"] / 2, box["w"] / 2), (-box["l"] / 2, box["w"] / 2),
                         (-box["l"] / 2, -box["w"] / 2), (box["l"] / 2, -box["w"] / 2))]


def poly_area(poly):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]))) / 2


def line_cross(p, q, a, b):
    dx, dy, ex, ey = q[0] - p[0], q[1] - p[1], b[0] - a[0], b[1] - a[1]
    den = dx * ey - dy * ex
    if abs(den) < 1e-9:
        return q
    t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den
    return p[0] + t * dx, p[1] + t * dy


def clip_poly(subject, clipper):
    """Sutherland-Hodgman cho đa giác lồi ngược chiều kim đồng hồ."""
    out = subject
    for (ax, ay), (bx, by) in zip(clipper, clipper[1:] + clipper[:1]):
        inside = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) >= 0
        src, out = out, []
        for p, q in zip(src, src[1:] + src[:1]):
            if inside(q):
                if not inside(p):
                    out.append(line_cross(p, q, (ax, ay), (bx, by)))
                out.append(q)
            elif inside(p):
                out.append(line_cross(p, q, (ax, ay), (bx, by)))
        if not out:
            return []
    return out


def bev_iou(a, b):
    inter = clip_poly(corners2d(a), corners2d(b))
    inter = poly_area(inter) if len(inter) >= 3 else 0.0
    union = a["l"] * a["w"] + b["l"] * b["w"] - inter
    return inter / union if union > 0 else 0.0


def axis_delta(a, b):
    """Góc giữa hai trục, gói về [0, 90°] vì cuboid đối xứng qua tâm."""
    d = abs(a - b) % math.pi
    return min(d, math.pi - d)


def signed_delta(a, b):
    d = abs((a - b) % math.tau)
    return min(d, math.tau - d)


# --- Ba luật mẫu lấy từ scripts/checks_starter.py ------------------------------

def rule_day(box, ctx):
    """R-TTV-01 · Đáy hộp phải chạm mặt đường trong 0,30 m (E2)."""
    ground = ctx.ground_z(box)
    bottom = box["z"] - box["h"] / 2
    return ["E2"] if ground is not None and abs(bottom - ground) > GROUND_GAP_MAX else []


def rule_size(box, ctx):
    """R-TTV-02 · Dài, rộng, cao trong khoảng Bảng 4.3 ± 15% (E3)."""
    bounds = ctx.size_range(box["cls"])
    return ["E3"] if any(not low <= box[axis] <= high
                         for axis, (low, high) in zip(("l", "w", "h"), bounds)) else []


def rule_pts(box, ctx):
    """R-TTV-03 · Dưới 5 điểm trong hộp thì phải soi camera trước khi giữ (E6)."""
    return ["E6"] if len(ctx.points_in_box(box)) < MIN_PTS else []


# --- Sáu luật nhóm viết thêm ---------------------------------------------------

def rule_axis(box, ctx):
    """R-TTV-04a · Trục dài của hộp lệch trục chính cụm điểm trên 45° (E1 lệch hướng)."""
    pts = ctx.blob(box)
    if len(pts) < MIN_PTS_AXIS:
        return []
    cov = np.cov(pts[:, :2].T)
    if not np.all(np.isfinite(cov)):
        return []
    vals, vecs = np.linalg.eigh(cov)
    if vals[0] <= 0 or vals[1] / vals[0] < ELONGATION_MIN:
        return []            # cụm không đủ dài thì chưa kết luận được hướng
    major = vecs[:, -1]
    axis = math.atan2(major[1], major[0])
    return ["E1"] if axis_delta(box["yaw"], axis) > AXIS_SKEW_MAX else []


def rule_reverse(box, ctx):
    """R-TTV-04b · Hộp quay ngược chiều các hộp cùng lớp quanh nó (E1 ngược đầu).

    Chỉ gắn cờ khi cụm bạn đã thuận nhau (độ tản góc ≤ 25°), nên không báo nhầm
    hai xe đậu đối đầu hay một mình một cluster.
    """
    peers = ctx.same_class(box, 12)
    if len(peers) < 3:
        return []
    angles = [other["yaw"] for other in peers]
    mean = math.atan2(sum(math.sin(a) for a in angles), sum(math.cos(a) for a in angles))
    if max(signed_delta(a, mean) for a in angles) > PEER_AGREE_MAX:
        return []
    return ["E1"] if signed_delta(box["yaw"], mean) > REVERSE_MAX else []


def rule_center(box, ctx):
    """R-TTV-05 · Tâm hộp lệch tâm cụm điểm quá 0,30 m (E7).

    Ước lượng tâm bằng **giữa hai cực của cụm điểm theo từng trục hộp** (percentil 2–98), không dùng
    trung bình cộng: trên 352 hộp pre-label thật, tâm trung bình cộng lệch trung vị 0,91 m vì LiDAR
    chỉ thấy nửa gần cảm biến, còn tâm theo cặp cực lệch trung vị 0,13 m (p90 0,77 m).
    """
    pts = ctx.points_in_box(box)
    if len(pts) < MIN_PTS_CENTER:
        return []
    u, v = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    au, av = c * u + s * v, -s * u + c * v
    mid = lambda a: (float(np.percentile(a, 98)) + float(np.percentile(a, 2))) / 2
    return ["E7"] if max(abs(mid(au)), abs(mid(av))) > CENTER_OFF_MAX else []


def rule_ghost(box, ctx):
    """R-TTV-06 · Thưa điểm và đáy sát mặt đường: nghi hộp ma từ mặt đất (E6)."""
    ground = ctx.ground_z(box)
    if len(ctx.points_in_box(box)) >= MIN_PTS or ground is None:
        return []
    return ["E6"] if abs((box["z"] - box["h"] / 2) - ground) <= 0.25 else []


def rule_type(box, ctx):
    """R-TTV-07 · Ranh giới Car/Truck cho bán tải và van (E4 sai lớp)."""
    if box["cls"] == "Car" and (box["l"] >= CAR_L_OVER or box["h"] >= CAR_H_OVER):
        return ["E4"]
    if box["cls"] == "Truck" and (SIZES["Car"][0][0] <= box["l"] <= SIZES["Car"][0][1]
                                 and box["h"] <= SIZES["Car"][2][1]):
        return ["E4"]
    return []


def rule_dup(box, ctx):
    """R-TTV-09 · Hai hộp cùng lớp chồng nhau trên 0,30 BEV-IoU là hộp trùng (E9)."""
    return ["E9"] if any(bev_iou(box, other) > DUP_IOU_MAX
                         for other in ctx.same_class(box, box["l"])) else []


def rule_occl(box, ctx):
    """R-TTV-08 · occluded=0 nhưng thưa điểm bất thường so với cùng lớp quanh đó (E8).

    Luật gợi ý kiểm lại thuộc tính che khuất, không tự đổi occluded trong snapshot.
    """
    peers = ctx.same_class(box, 15)
    if box["occluded"] or len(peers) < 3:
        return []
    mine = len(ctx.points_in_box(box))
    median = statistics.median(sorted(len(ctx.points_in_box(other)) for other in peers))
    return ["E8"] if median >= 2 * MIN_PTS and mine < 0.4 * median else []


def load_snapshot(path):
    boxes = {}
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS) <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: thiếu cột snapshot")
        for row in reader:
            f, ident = row["frame"], row["id"]
            key = f, ident
            box = {k: float(row[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
            if (key in seen or not ident or row["class"] not in SIZES
                    or not all(map(math.isfinite, box.values()))
                    or min(box["l"], box["w"], box["h"]) <= 0
                    or row["occluded"] not in {"0", "1"}):
                raise ValueError(f"{path}:{reader.line_num}: hộp không hợp lệ hoặc trùng ID")
            seen.add(key)
            if math.hypot(box["x"], box["y"]) <= 50:
                boxes.setdefault(f, []).append(dict(box, frame=f, id=ident, cls=row["class"],
                                                    occluded=row["occluded"] == "1"))
    return boxes


def load_points(data_dir, frame):
    match = re.fullmatch(r"s(\d{2})f(\d{2})", frame)
    if match is None:
        raise ValueError(f"Frame không hợp lệ: {frame}")
    seq, idx = match.groups()
    files = sorted((data_dir / f"sequence_{seq}" / "lidar").glob("*.bin"))
    if int(idx) >= len(files):
        raise ValueError(f"Không tìm thấy BIN VF cho {frame}")
    path = files[int(idx)]
    if not path.stat().st_size or path.stat().st_size % 16:
        raise ValueError(f"{path}: kích thước BIN không hợp lệ")
    return np.fromfile(path, dtype="<f4").reshape(-1, 4)


def compare_flags(flags, boxes, audit):
    """Đối chiếu nhanh MỘT snapshot chưa sửa. Không dùng cho _K2 vì lỗi đã được sửa ở đó."""
    comparable = {(box["frame"], box["id"]) for frame in boxes.values() for box in frame}
    with audit.open(newline="", encoding="utf-8-sig") as handle:
        rows = csv.DictReader(handle)
        if not {"frame", "box_id", "ma_loi"} <= set(rows.fieldnames or ()):
            raise ValueError("Nhật ký thiếu frame, box_id hoặc ma_loi")
        keys = {(r["frame"], r["box_id"], r["ma_loi"]) for r in rows if r["ma_loi"]}
    observed = {key for key in keys if key[:2] in comparable}
    raised = {(f, ident, code) for f, ident, code, _ in flags}
    hits = len(observed & raised)
    return {"khop": hits, "audit_so_duoc": len(observed), "audit_ngoai_mau": len(keys - observed),
            "co_duy_nhat": len(raised), "recall": hits / len(observed) if observed else None,
            "precision": hits / len(raised) if raised else None}


def write_flags(handle, flags):
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(("frame", "box_id", "ma_loi", "luat"))
    writer.writerows(flags)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--data-vf", type=Path, required=True)
    parser.add_argument("--audit", type=Path,
                        help="Chỉ thử nhanh trên MỘT snapshot chưa sửa. Số cho báo cáo dùng scripts/script_eval.py")
    parser.add_argument("--out", type=Path, help="Ghi cờ CSV UTF-8 trực tiếp vào tệp")
    args = parser.parse_args()
    rules = [(f"R_{name[5:].upper()}", rule) for name, rule in globals().items()
             if name.startswith("rule_") and callable(rule)]
    try:
        boxes = load_snapshot(args.snapshot)
        flags = []
        for frame, rows in boxes.items():
            ctx = Context(load_points(args.data_vf, frame), rows)
            for box in rows:
                for label, rule in rules:
                    flags.extend((frame, box["id"], code, label) for code in rule(box, ctx))
        summary = {"cuboid": sum(map(len, boxes.values())), "co": len(flags)}
        if args.audit:
            summary.update(compare_flags(flags, boxes, args.audit))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    if args.out:
        with args.out.open("w", encoding="utf-8", newline="") as handle:
            write_flags(handle, flags)
    else:
        write_flags(sys.stdout, flags)
    print(json.dumps(summary, ensure_ascii=False), file=sys.stderr)


if __name__ == "__main__":
    main()
