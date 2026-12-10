"""Frame checks must reject mismatched tasks even when they already contain labels."""

import csv
import importlib.util
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

def _repo_root() -> Path:
    """Tim goc repo gan nhat co ca ket-qua/ va scripts/ (de chay duoc tu local/dung-cu)."""
    for parent in Path(__file__).resolve().parents:
        if (parent / "ket-qua").is_dir() and (parent / "scripts").is_dir():
            return parent
    return Path(__file__).resolve().parents[1]

ROOT = _repo_root()


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class HandoffSafetyTest(unittest.TestCase):
    def test_existing_labeled_task_with_wrong_frames_is_rejected(self):
        setup = load("day24_setup")
        task = Mock(name="task")
        task.name = "DAY24-TTV-L3"
        task.get_meta.return_value.frames = [SimpleNamespace(name="s05f24.pcd")]
        task.get_annotations.return_value.shapes = [object()]
        with patch.dict(sys.modules, {"cvat_sdk": SimpleNamespace(models=Mock())}):
            with self.assertRaises(SystemExit):
                setup.push_shapes(task, ["s02f19"], {})
        task.get_annotations.assert_not_called()
        task.update_annotations.assert_not_called()

    def test_existing_matching_shapes_are_kept(self):
        setup = load("day24_setup")
        task = Mock()
        task.get_meta.return_value.frames = [SimpleNamespace(name="s02f19.pcd")]
        task.get_annotations.return_value = SimpleNamespace(shapes=[object()], tracks=[], tags=[])
        with patch.dict(sys.modules, {"cvat_sdk": SimpleNamespace(models=Mock())}):
            self.assertIn("giữ nguyên", setup.push_shapes(task, ["s02f19"], {}))
        task.update_annotations.assert_not_called()

    def test_reusing_same_name_task_checks_frames(self):
        setup = load("day24_setup")
        task = Mock(id=22)
        task.name = "DAY24-TTV-L3"
        task.get_meta.return_value.frames = [SimpleNamespace(name="s05f24.pcd")]
        client = Mock()
        client.tasks.list.return_value = [task]
        client.tasks.retrieve.return_value = task
        modules = {"cvat_sdk.core.proxies.tasks": SimpleNamespace(ResourceType=Mock())}
        with patch.dict(sys.modules, modules):
            with self.assertRaises(SystemExit):
                setup.ensure_task(client, task.name, Path("unused.zip"), 6, False, ["s02f19"])
        task.delete.assert_not_called()
        client.tasks.create_from_data.assert_not_called()

    def check_export(self, existing, wrong):
        snapshots = load("snapshot_all")
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            schedule = folder / "schedule.csv"
            schedule.write_text("lat,frames,T,K1,K2\nL1,s01f00,A,B,C\n", encoding="utf-8")
            out = folder / "r1_L1_T.csv"

            def write_export(*args, **kwargs):
                with out.open("w", newline="", encoding="utf-8") as handle:
                    writer = csv.writer(handle)
                    writer.writerow(["frame"])
                    writer.writerow(["s05f24" if wrong else "s01f00"])
                return SimpleNamespace(returncode=0, stdout="exported", stderr="")

            if existing:
                write_export()
            with patch.object(snapshots, "ask_credentials", return_value=("u", "secret")), \
                    patch.object(snapshots.subprocess, "run", side_effect=write_export) as run:
                result = snapshots.main(["--round", "1", "--stage", "T", "--tasks", "22",
                                         "--schedule", str(schedule), "--out-dir", str(folder)])
                if existing:
                    run.assert_not_called()
            self.assertEqual(result, 1 if wrong else 0)

    def test_new_wrong_snapshot_returns_failure(self):
        self.check_export(existing=False, wrong=True)

    def test_existing_wrong_snapshot_returns_failure(self):
        self.check_export(existing=True, wrong=True)

    def test_matching_snapshot_succeeds(self):
        self.check_export(existing=False, wrong=False)


if __name__ == "__main__":
    unittest.main()
