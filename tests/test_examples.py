"""배포 원본의 예상 수치와 오류 처리를 확인합니다. 결과는 임시 폴더에 씁니다."""

import csv
import json
from importlib.util import find_spec
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
HAS_ML = all(find_spec(name) for name in ("numpy", "pandas", "matplotlib", "sklearn"))


def run(script, *args, folder=ROOT, check=True):
    return subprocess.run(
        [sys.executable, str(folder / script), *args],
        check=check, capture_output=True, text=True, encoding="utf-8",
    )


class LabTest(unittest.TestCase):
    def test_average(self):
        output = run("01_basics.py").stdout
        self.assertIn("총점 240점", output)
        self.assertIn("평균 80.0점", output)
        self.assertIn("목표 달성", output)

    def test_training_data(self):
        text = run("02_data.py").stdout
        self.assertIn("학습 데이터 20건", text)
        self.assertIn("평균 67.5점", text)

    def test_predictions(self):
        for hours, expected in [("1", 45), ("6", 70), ("7.5", 77.5), ("10", 90)]:
            with self.subTest(hours=hours):
                text = run("03_regression.py", "--hours", hours).stdout
                self.assertIn(f"{hours}시간 예측  |  {expected:.1f}점", text)
                self.assertIn("평균값 기준 MAE  |  11.30점", text)
                self.assertIn("선형회귀 MAE     |  3.00점", text)

    def test_hours_out_of_range(self):
        for invalid in ["nan", "0", "10.5", "x"]:
            proc = run("03_regression.py", "--hours", invalid, check=False)
            self.assertEqual(proc.returncode, 2)

    def test_test_data_does_not_train_model(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("03_regression.py", "lab_io.py"):
                shutil.copy(ROOT / name, folder)
            shutil.copytree(ROOT / "data", folder / "data")
            (folder / "data/test.csv").write_text("hours,score\n6,100\n", encoding="utf-8")
            result = run("03_regression.py", folder=folder).stdout
            self.assertIn("6시간 예측  |  70.0점", result)
            self.assertIn("선형회귀 MAE     |  30.00점", result)

    @unittest.skipUnless(HAS_ML, "04용 패키지 미설치")
    def test_model_files(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("04_sklearn.py", "lab_io.py"):
                shutil.copy(ROOT / name, folder)
            shutil.copytree(ROOT / "data", folder / "data")
            run("04_sklearn.py", folder=folder)
            out = folder / "output"
            expected = json.loads((ROOT / "expected/metrics.json").read_text(encoding="utf-8"))
            self.assertEqual(json.loads((out / "metrics.json").read_text(encoding="utf-8")), expected)
            with (out / "predictions.csv").open(encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            errors = [float(row["absolute_error"]) for row in rows]
            self.assertEqual(errors, [3, 2, 5, 1, 4])
            self.assertTrue((out / "regression.png").read_bytes().startswith(b"\x89PNG\r\n\x1a\n"))

    @unittest.skipUnless(HAS_ML, "분류용 패키지 미설치")
    def test_bonus(self):
        text = run("bonus_logs.py").stdout
        self.assertIn("3/4 = 75%", text)
        self.assertEqual(text.count("오탐"), 1)
