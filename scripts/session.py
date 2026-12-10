"""Build an L1…LN handoff schedule from coach-assigned frame IDs.

Round 1: K1 = next member, K2 = the one after. Round 2 swaps the two reviewer roles
(K1 = member i+2, K2 = member i+1), so each person reviews a new author first and the
K1 miss counts of round 1 and round 2 do not come from the same author–reviewer pairs.
"""

import argparse
import csv
import hashlib
import io
from pathlib import Path
import re
import sys


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames", type=Path, help="Một mã sSSfII trên mỗi dòng, theo thứ tự coach cấp")
    parser.add_argument("members", nargs="+", help="Bí danh thành viên, cùng thứ tự ở cả hai vòng")
    parser.add_argument("--round", type=int, choices=(1, 2), default=1, help="2 = lịch v2 cho vòng 2")
    parser.add_argument("--out", type=Path, help="Ghi lịch CSV UTF-8 trực tiếp vào tệp")
    args = parser.parse_args()
    frames = args.frames.read_text(encoding="utf-8-sig").split()
    total = len(args.members)
    if not (3 <= total <= 5 and len(set(args.members)) == total):
        parser.error("Cần 3–5 bí danh riêng biệt")
    if (len(frames) != total * 6 or len(set(frames)) != len(frames)
            or any(re.fullmatch(r"s\d{2}f\d{2}", frame) is None for frame in frames)):
        parser.error("Cần đúng 6 frame hợp lệ và khác nhau cho mỗi thành viên")
    payload = "\n".join(frames) + "\n"
    print(f"SHA256 danh sách frame: {hashlib.sha256(payload.encode()).hexdigest()}", file=sys.stderr)
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    k1_step, k2_step = (1, 2) if args.round == 1 else (2, 1)
    writer.writerow(("lat", "frames", "T", "K1", "K2"))
    for i, author in enumerate(args.members):
        writer.writerow((f"L{i+1}", " ".join(frames[6*i:6*i+6]), author,
                         args.members[(i + k1_step) % total], args.members[(i + k2_step) % total]))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(buffer.getvalue(), encoding="utf-8", newline="")
    else:
        sys.stdout.write(buffer.getvalue())


if __name__ == "__main__":
    main()
