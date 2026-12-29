"""03과 04에서 공통으로 사용하는 입력 처리 함수입니다."""

import argparse
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def get_hours():
    parser = argparse.ArgumentParser(description="공부 시간에 따른 시험 점수 예측")
    parser.add_argument("--hours", type=float, default=6.0, help="1~10시간. 기본값은 6")
    args = parser.parse_args()
    if not 1 <= args.hours <= 10:
        parser.error("--hours에는 1~10 사이의 숫자를 지정하세요.")
    return args.hours


def read_pairs(name):
    """CSV를 (공부 시간, 점수) 튜플의 리스트로 변환합니다."""
    path = ROOT / "data" / name
    pairs = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != ["hours", "score"]:
            raise SystemExit(f"{name}의 첫 줄은 hours,score 이어야 합니다.")
        for line, row in enumerate(reader, start=2):
            try:
                hour = float(row["hours"])
                score = float(row["score"])
            except (ValueError, TypeError):
                raise SystemExit(f"{name} {line}행의 숫자를 확인하세요.") from None
            if None in row or not (1 <= hour <= 10 and 0 <= score <= 100):
                raise SystemExit(f"{name} {line}행을 확인하세요. 시간 1~10, 점수 0~100")
            pairs.append((hour, score))
    if not pairs:
        raise SystemExit(f"{name}에 데이터가 없습니다.")
    if name == "train.csv" and len({hour for hour, _ in pairs}) < 2:
        raise SystemExit("학습하려면 서로 다른 공부 시간이 두 개 이상 필요합니다.")
    return pairs
