"""Summarize confirmed errors from the inspection log and handoff schedule."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
import sys


def read_rows(path, required):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not required <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: thiếu cột bắt buộc")
        return list(reader)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("audit", type=Path)
    parser.add_argument("--schedule", type=Path, required=True, help="CSV theo vòng đang kiểm")
    parser.add_argument("--out", type=Path, help="Ghi báo cáo JSON UTF-8 trực tiếp vào tệp")
    args = parser.parse_args()
    try:
        audit = read_rows(args.audit, {"round", "lat", "frame", "box_id", "tac_gia", "nguoi_kiem",
                                       "luot", "ma_loi", "nguon_loi"})
        schedule = read_rows(args.schedule, {"lat", "K1"})
        reviewers = {row["lat"]: row["K1"] for row in schedule}
        if len(reviewers) != len(schedule) or any(not lat or not k1 for lat, k1 in reviewers.items()):
            raise ValueError("Lịch chuyền thiếu mã phần việc, tên K1 hoặc có dòng trùng")
        by_author = Counter()
        missed = Counter()
        author_keys = set()
        missed_keys = set()
        for row in audit:
            lat, source, error = (row[k] for k in ("lat", "nguon_loi", "ma_loi"))
            if not error or lat not in reviewers:
                raise ValueError(f"Nhật ký thiếu mã lỗi hoặc phần việc {lat} không có trong lịch")
            # Old forms may use A–E. Use the same spelling in the schedule and log.
            key = tuple(row[k] for k in ("round", "lat", "frame", "box_id", "ma_loi", "nguon_loi"))
            has_id = bool(row["box_id"].strip())
            if source == "T" and (not has_id or key not in author_keys):
                by_author[row["tac_gia"], error] += 1
                if has_id:
                    author_keys.add(key)
            if row["luot"] == "3" and source in {"T", "PL"} and (not has_id or key not in missed_keys):
                missed[reviewers[lat], error] += 1
                if has_id:
                    missed_keys.add(key)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    if not audit:
        print("Cảnh báo: nhật ký không có dòng nào nên hai bảng dưới rỗng. Đây chưa phải kết quả "
              "kiểm — đừng dùng nó để báo đủ hồ sơ.", file=sys.stderr)
    report = {
        "loi_tac_gia": [{"tac_gia": k, "ma_loi": code, "so_loi": count}
                       for (k, code), count in sorted(by_author.items())],
        "loi_con_ton_sau_k1": [{"k1": k, "ma_loi": code, "so_loi": count}
                             for (k, code), count in sorted(missed.items())],
    }
    payload = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        args.out.write_text(payload + "\n", encoding="utf-8")
    else:
        print(payload)


if __name__ == "__main__":
    main()
