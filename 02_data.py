"""02. 학습용 CSV를 한 줄씩 읽고 각 열의 범위와 평균을 확인합니다."""

import csv
from pathlib import Path
from statistics import mean

# 프로그램 파일이 있는 폴더에서 시작하므로 어디서 실행해도 같은 CSV를 읽습니다.
path = Path(__file__).resolve().parent / "data" / "train.csv"
hours = []
scores = []

with path.open(encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file):
        # CSV의 값은 문자열입니다. 산술 연산 전에 숫자로 바꿉니다.
        hours.append(float(row["hours"]))
        scores.append(float(row["score"]))

print(f"학습 데이터 {len(scores)}건")
print(f"공부 시간 {min(hours):g}~{max(hours):g}시간  |  평균 {mean(hours):.1f}시간")
print(f"시험 점수 {min(scores):g}~{max(scores):g}점  |  평균 {mean(scores):.1f}점")
