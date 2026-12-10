"""Export a Day 24 CVAT 3D task as a local snapshot CSV."""

import argparse
import csv
import getpass
import math
import os
from pathlib import Path
import re
import sys

from cvat_sdk import make_client


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", required=True)
    parser.add_argument("--user", required=True)
    parser.add_argument("--task", type=int, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    secret = os.environ.get("CVAT_PASSWORD") or getpass.getpass("Mật khẩu CVAT: ")
    with make_client(args.host, credentials=(args.user, secret)) as client:
        task = client.tasks.retrieve(args.task)
        annotation = task.get_annotations()
        if annotation.tracks or annotation.tags:
            parser.error("Day 24 cần cuboid ở chế độ Shape cho từng frame")
        meta = task.get_meta()
        frames = [Path(frame.name).stem.removesuffix("_pcd") for frame in meta.frames]
        if len(set(frames)) != len(frames) or any(re.fullmatch(r"s\d{2}f\d{2}", f) is None for f in frames):
            parser.error("Task thiếu tên frame duy nhất theo dạng sSSfII")
        labels = {label.id: label.name for label in task.get_labels()}
        rows = []
        for shape in annotation.shapes:
            # shape.frame is already a task-relative index into meta.frames, not a source frame number
            offset = shape.frame
            if (shape.type.value != "cuboid" or len(shape.points) != 16
                    or not 0 <= offset < len(frames)):
                parser.error("Task có hình dạng hoặc frame ngoài quy ước Day 24")
            x, y, z, rx, ry, yaw, length, width, height = shape.points[:9]
            if (abs(rx) > 1e-6 or abs(ry) > 1e-6
                    or not all(map(math.isfinite, shape.points[:9])) or min(length, width, height) <= 0):
                parser.error("Cuboid phải thẳng đứng, có tọa độ hữu hạn và kích thước dương")
            rows.append((frames[offset], shape.id, labels[shape.label_id], x, y, z, length, width,
                         height, yaw % math.tau, int(shape.occluded)))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with args.out.open("x", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow("frame,id,class,x,y,z,l,w,h,yaw,occluded".split(","))
            writer.writerows(sorted(rows))
    except FileExistsError:
        parser.error(f"{args.out} đã có. Dùng tên snapshot mới.")
    print(f"{len(rows)} cuboid, {len(frames)} frame -> {args.out}")


if __name__ == "__main__":
    main()
