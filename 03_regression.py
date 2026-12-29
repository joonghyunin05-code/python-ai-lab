"""03. Python 표준 라이브러리로 직선을 학습하고 두 가지 예측법을 비교합니다."""

from statistics import linear_regression, mean

from lab_io import get_hours, read_pairs

hours = get_hours()
train = read_pairs("train.csv")
x = [hour for hour, score in train]
y = [score for hour, score in train]

# 학습에는 train.csv만 사용합니다. 기울기와 절편은 데이터에서 구합니다.
slope, intercept = linear_regression(x, y)
baseline = mean(y)


def predict(hour):
    return slope * hour + intercept


print(f"학습한 식  |  예측 점수 = {slope:.2f} × 공부 시간 + {intercept:.2f}")
print(f"{hours:g}시간 예측  |  {predict(hours):.1f}점")

# 평가용 데이터로 정답을 대조합니다. 반올림은 출력할 때만 합니다.
errors = []
base_errors = []
for hour, actual in read_pairs("test.csv"):
    prediction = predict(hour)
    errors.append(abs(actual - prediction))
    base_errors.append(abs(actual - baseline))

print(f"평가 {len(errors)}건  |  절대 오차 {[round(e, 2) for e in errors]}")
print(f"평균값 기준 MAE  |  {mean(base_errors):.2f}점")
print(f"선형회귀 MAE     |  {mean(errors):.2f}점")
