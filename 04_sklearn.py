"""04. scikit-learn으로 같은 실험을 반복하고 평가 결과와 그래프를 저장합니다."""

import json

import matplotlib
matplotlib.use("Agg")  # GUI가 없는 서버에서도 PNG를 만듭니다.
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error

from lab_io import ROOT, get_hours, read_pairs

hours = get_hours()
train = pd.DataFrame(read_pairs("train.csv"), columns=["hours", "score"])
test = pd.DataFrame(read_pairs("test.csv"), columns=["hours", "score"])

# X는 2차원 표, y는 1차원 열입니다. shape은 각각 (20, 1)과 (20,)입니다.
X_train = train[["hours"]]
y_train = train["score"]
model = LinearRegression()
model.fit(X_train, y_train)

# 한 사람의 점수 예측과 모델 전체의 평가를 구분합니다.
sample = pd.DataFrame({"hours": [hours]})
score = float(model.predict(sample)[0])
test["predicted"] = model.predict(test[["hours"]])
test["absolute_error"] = (test["score"] - test["predicted"]).abs()
mae = mean_absolute_error(test["score"], test["predicted"])
baseline_mae = (test["score"] - y_train.mean()).abs().mean()

print(f"학습 X {X_train.shape}  |  y {y_train.shape}")
print(f"{hours:g}시간 예측  |  {score:.1f}점")
print(f"평균값 기준 MAE  |  {baseline_mae:.2f}점")
print(f"선형회귀 MAE     |  {mae:.2f}점")

output = ROOT / "output"
output.mkdir(exist_ok=True)
metrics = {
    "train_rows": len(train), "test_rows": len(test),
    "slope": round(float(model.coef_[0]), 6),
    "intercept": round(float(model.intercept_), 6),
    "input_hours": hours, "predicted_score": round(score, 4),
    "baseline_mae": round(float(baseline_mae), 4), "mae": round(float(mae), 4),
}
(output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
test.to_csv(output / "predictions.csv", index=False, float_format="%.2f")

# 그래프는 영문 레이블을 사용해 한글 글꼴이 없는 서버에서도 표시됩니다.
grid = pd.DataFrame({"hours": np.linspace(X_train.hours.min(), X_train.hours.max(), 100)})
fig, ax = plt.subplots(figsize=(8.6, 5.1), layout="constrained")
ax.set_title("Study hours and exam scores", loc="left", size=17, pad=15, weight="bold")
ax.grid(axis="y", color="#dbe2e8")
ax.set_axisbelow(True)
ax.scatter(train.hours, train.score, color="#087968", s=44, label="Train")
ax.scatter(test.hours, test.score, color="#b24813", marker="D", s=48, label="Test")
ax.plot(grid.hours, model.predict(grid), color="#204f98", label="Regression")
ax.axhline(y_train.mean(), color="#667687", linestyle="--", label="Training mean")
ax.scatter([hours], [score], s=190, facecolor="none", edgecolor="#204f98",
           linewidth=2, zorder=4, label=f"Prediction ({hours:g} h, {score:.1f} pts)")
ax.set(xlabel="Study hours", ylabel="Score (points)", xticks=range(1, 11))
ax.spines[["right", "top"]].set_visible(False)
ax.legend(loc="upper left", frameon=False, fontsize=9)
fig.savefig(output / "regression.png", dpi=150)
plt.close(fig)
print("저장  |  output/metrics.json, output/predictions.csv, output/regression.png")
