import types
"""Tests for the content-level submission tools (no CVAT, no LiDAR needed).

Run: python -m unittest discover -s tests
"""

import csv
from collections import Counter
import importlib.util
from pathlib import Path
import shutil
import tempfile

import numpy as np
import unittest

def _repo_root() -> Path:
    """Tim goc repo gan nhat co ca ket-qua/ va scripts/ (de chay duoc tu local/dung-cu)."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "ket-qua").is_dir() and (parent / "scripts").is_dir():
            return parent
    return Path(__file__).resolve().parents[1]

ROOT = _repo_root()
FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_snapshot(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def box(i, frame, cls="Car", x=10.0, y=0.0, z=-0.95, l=4.4, w=1.8, h=1.5, yaw=0.0, occ=0):
    return {"frame": frame, "id": str(i), "class": cls, "x": x, "y": y, "z": z,
            "l": l, "w": w, "h": h, "yaw": yaw, "occluded": occ}


class Fixture(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="day24-hoso-")
        self.addClassCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.snapshots = self.folder / "snapshots"
        schedule = self.folder / "schedule.csv"
        schedule.write_text(
            "lat,frames,T,K1,K2\n"
            "L1,s01f00 s01f01,A,B,C\n"
            "L2,s02f00 s02f01,B,C,A\n", encoding="utf-8")
        self.schedule = schedule


class R0StatsTest(Fixture):
    def setUp(self):
        super().setUp()
        write_snapshot(self.snapshots / "r0_L1.csv", [
            box(1, "s01f00"), box(2, "s01f00", x=10.4, y=0.2),                  # E9 trùng nhau
            box(3, "s01f01", cls="Car", l=7.0),                                 # E3 + Car quá dài (E4)
        ])
        write_snapshot(self.snapshots / "r0_L2.csv", [box(1, "s02f00", cls="Truck", occ=1)])

    def stats(self):
        stats = load("r0_stats")
        schedule = {"L1": ["s01f00", "s01f01"], "L2": ["s02f00", "s02f01"]}
        rows = []
        for lat in ("L1", "L2"):
            rows += [dict(r, lat=lat) for r in stats.read_rows(self.snapshots / f"r0_{lat}.csv")]
        checks = stats.load_group_checks(ROOT / "ket-qua/checks.py")
        return stats, stats.geometry_stats(rows, schedule, checks.SIZES, checks.bev_iou)

    def test_finds_size_type_and_duplicate_flags_from_csv_only(self):
        stats, out = self.stats()
        self.assertEqual(out["boxes"], 4)
        self.assertEqual([(r[1], r[3]) for r in out["bad_size"]], [("3", "l")])
        self.assertIn(("s01f01", "3", "Car"), out["bad_type"])
        self.assertEqual([(r[1], r[2], r[3]) for r in out["dup"]], [("s01f00", "1", "2")],
                         "hai hộp Car gần trùng phải bị E9")
        self.assertEqual(out["occluded"], 1)

    def test_markdown_is_reproducible_and_states_limits(self):
        stats, out = self.stats()
        text = stats.build_markdown([("L1", out)], [], "", None, ROOT / "ket-qua/checks.py",
                                    ["r0_L1.csv"], "abc123", note="Nguồn: Day 14")
        self.assertIn("scripts/r0_stats.py", text)
        self.assertIn("Nguồn: Day 14", text)
        self.assertIn("chưa phải nhãn đã kiểm chéo", text)
        self.assertIn("| L1 |", text)


class HosoCheckTest(Fixture):
    def setUp(self):
        super().setUp()
        self.hoso = load("hoso_check")
        shutil.copyfile(ROOT / "ket-qua/checks.py", self.folder / "checks.py")
        write_snapshot(self.snapshots / "r0_L1.csv", [box(1, "s01f00"), box(2, "s01f01")])
        write_snapshot(self.snapshots / "r0_L2.csv", [box(7, "s02f00")])

    def audit(self, rows, name="audit_log_r1.csv"):
        template = (ROOT / "templates/audit_log_r1.csv").read_text(encoding="utf-8").strip().split(",")
        with (self.folder / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, template)
            writer.writeheader()
            writer.writerows(rows)

    def test_missing_files_are_reported_as_thieu(self):
        results = self.hoso.check_submission(self.folder, "round-1")
        status = dict((name, state) for name, state, _ in results)
        self.assertEqual(status["audit_log_r1.csv"], "THIEU")
        self.assertEqual(status["snapshots/r1_L1_T.csv"], "THIEU")
        self.assertEqual(status["snapshots/r0_L1.csv"], "DA CO")

    def test_header_only_audit_is_trong_not_complete(self):
        self.audit([])
        results = {name: (state, note) for name, state, note
                   in self.hoso.check_submission(self.folder, "round-1")}
        self.assertEqual(results["audit_log_r1.csv"][0], "TRONG")
        self.assertEqual(results["checks.py"][0], "DA CO")

    def test_box_id_absent_from_snapshot_is_lech(self):
        write_snapshot(self.snapshots / "r1_L1_T.csv", [box(1, "s01f00")])
        self.audit([{"round": "1", "lat": "L1", "frame": "s01f00", "box_id": "99", "class": "Car",
                     "tac_gia": "A", "nguoi_kiem": "B", "luot": "2", "ma_loi": "E2", "muc": "chinh",
                     "da_sua": "co", "nguon_loi": "PL", "ghi_chu": "đáy hở 0,45 m"}])
        results = {name: (state, note) for name, state, note
                   in self.hoso.check_submission(self.folder, "round-1")}
        self.assertEqual(results["audit_log_r1.csv"][0], "LECH")
        self.assertIn("box_id", results["audit_log_r1.csv"][1])

    def test_consistent_audit_rows_are_daco(self):
        write_snapshot(self.snapshots / "r1_L1_T.csv", [box(1, "s01f00")])
        self.audit([{"round": "1", "lat": "L1", "frame": "s01f00", "box_id": "1", "class": "Car",
                     "tac_gia": "A", "nguoi_kiem": "B", "luot": "2", "ma_loi": "E2", "muc": "chinh",
                     "da_sua": "co", "nguon_loi": "T", "ghi_chu": "view Side: đáy trên nền 0,45 m"}])
        results = {name: state for name, state, _ in self.hoso.check_submission(self.folder, "round-1")}
        self.assertEqual(results["audit_log_r1.csv"], "DA CO")

    def test_snapshot_with_frames_outside_schedule_is_lech(self):
        write_snapshot(self.snapshots / "r1_L1_T.csv", [box(1, "s09f09")])
        results = {name: state for name, state, _ in self.hoso.check_submission(self.folder, "round-1")}
        self.assertEqual(results["snapshots/r1_L1_T.csv"], "LECH")

    def test_markdown_placeholders_and_empty_tables_detected(self):
        report = self.folder / "script_report.md"
        report.write_text("# Báo cáo\n\n## Recall\n\n| Chỉ số | Giá trị |\n| --- | --- |\n| recall | |\n"
                          "| precision | — |\n\nCòn <điền> số.\n", encoding="utf-8")
        state, note = self.hoso.markdown_state(report)
        self.assertEqual(state, "TRONG")
        self.assertIn("Recall", note)
        self.assertIn("ô chờ", note)

    def test_schedule_r2_must_swap_reviewers(self):
        results = []
        self.hoso.second_round_swap(self.folder, results)
        self.assertEqual(dict((n, s) for n, s, _ in results)["schedule_r2.csv"], "THIEU")
        (self.folder / "schedule_r2.csv").write_text(
            "lat,frames,T,K1,K2\nL1,s01f00 s01f01,A,C,B\nL2,s02f00 s02f01,B,A,C\n", encoding="utf-8")
        results = []
        self.hoso.second_round_swap(self.folder, results)
        self.assertEqual(results[0][1], "DA CO", "đổi đúng chỗ K1/K2 thì đạt")
        (self.folder / "schedule_r2.csv").write_text(
            "lat,frames,T,K1,K2\nL1,s01f00 s01f01,A,B,C\nL2,s02f00 s02f01,B,C,A\n", encoding="utf-8")
        results = []
        self.hoso.second_round_swap(self.folder, results)
        self.assertEqual(results[0][1], "LECH", "vòng 2 phải đổi chỗ K1/K2, không giữ nguyên cặp kiểm")



class DoNghiemTest(unittest.TestCase):
    """Hai phuong do doc lap va bang mau QC trong scripts/do_nghiem.py."""

    @classmethod
    def setUpClass(cls):
        cls.dn = load("do_nghiem")
        cls.checks = cls.dn.load(ROOT / "ket-qua/checks.py")
        rng = np.random.default_rng
        ground = np.c_[rng(3).uniform(-30, 30, 30000), rng(4).uniform(-30, 30, 30000),
                       np.full(30000, -1.7), np.zeros(30000)]
        cls.pts = ground.astype("<f4")

    def box(self, x=10.0, z=-0.35, yaw=0.0):
        return {"frame": "s01f00", "id": "1", "x": x, "y": 0.0, "z": z, "l": 4.4, "w": 1.8,
                "h": 1.5, "yaw": yaw, "cls": "Car", "occluded": False}

    def test_floating_box_reported_and_adjudicated(self):
        box = self.box()
        ctx = self.checks.Context(self.pts, [box])
        codes, confirm, doubt, m = self.dn.measure(self.checks, self.pts, box, ctx, -1.7)
        self.assertIn("E2", codes)
        self.assertIn("E2", confirm + doubt)
        self.assertGreater(abs(m["gap_a"]), 0.3)

    def test_clean_box_not_flagged_for_e2_e7(self):
        box = self.box(z=-0.95)
        ctx = self.checks.Context(self.pts, [box])
        codes, _c, _d, _m = self.dn.measure(self.checks, self.pts, box, ctx, -1.7)
        self.assertNotIn("E2", codes)
        self.assertNotIn("E7", codes)

    def test_e5_skips_points_covered_by_a_box(self):
        rng = np.random.default_rng
        blob = np.c_[rng(7).uniform(8.5, 11.5, 900), rng(8).uniform(-0.9, 0.9, 900),
                     rng(9).uniform(-1.6, -0.2, 900), np.zeros(900)].astype("<f4")
        self.assertEqual(self.dn.e5_candidates(np.vstack([self.pts, blob]), [self.box(z=-0.95)], -1.7), [],
                         "cum diem trong hop khong duoc tinh la thieu vat")
        far = blob.copy()
        far[:, 0] += 13.0   # van trong pham vi 30 m, cach xa hop
        self.assertTrue(self.dn.e5_candidates(np.vstack([self.pts, far]), [self.box(z=-0.95)], -1.7),
                        "cum diem xa hop phai sinh nghi E5")

    def test_write_qc_respects_quota_and_verdicts(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = [{"lat": f"L{(i % 5) + 1}", "frame": f"s01f{i // 5:02d}", "box_id": str(i),
                     "class": "Car", "dist_m": 12.0, "ma_loi": "E7", "xac_minh": "E7",
                     "nghi_nho": "", "ket_luan": "sai", "npts": 40, "ho_day_A": "0.05",
                     "ho_day_B": "0.04", "tam_lech_A": "0.6", "tam_lech_B": "0.7"}
                    for i in range(150)]
            args = types.SimpleNamespace(seed=1, qc_out=Path(tmp) / "qc5.csv")
            n = self.dn.write_qc(args, {f"L{k}": ["s01f00"] for k in range(1, 6)}, rows)
            table = list(csv.DictReader(args.qc_out.read_text(encoding="utf-8-sig").splitlines()))
            per = Counter(r["lat"] for r in table)
            self.assertEqual((n, len(table)), (60, 60))
            self.assertTrue(all(v >= 10 for v in per.values()), per)
            self.assertTrue(all(r["dung_sai"] == "sai" and r["muc"] == "chinh" for r in table))


if __name__ == "__main__":
    unittest.main()
