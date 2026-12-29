"""가상 로그인 기록을 '정상'과 '검토 필요'로 분류해 오탐을 살펴봅니다."""

from sklearn.tree import DecisionTreeClassifier

# 한 행은 한 계정에서 10분 동안 발생한 로그인 실패 횟수입니다.
# scikit-learn은 입력 특성이 하나여도 각 행을 리스트로 받습니다.
X_train = [[0], [1], [2], [4], [5], [7], [9], [13]]
y_train = [0, 0, 0, 0, 1, 1, 1, 1]  # 0은 정상, 1은 검토 필요

# 깊이가 1인 트리는 데이터를 두 그룹으로 나누는 경계 하나를 학습합니다.
model = DecisionTreeClassifier(max_depth=1, random_state=42)
model.fit(X_train, y_train)
print(f"학습한 기준  |  10분간 실패 횟수 > {model.tree_.threshold[0]:.1f}이면 검토 필요")

# 학습에 쓰지 않은 네 계정입니다. 6회 실패한 계정은 본인 확인을 마친 정상 사례입니다.
X_test = [[3], [6], [8], [11]]
y_test = [0, 0, 1, 1]
predictions = model.predict(X_test)
labels = ["정상", "검토 필요"]
correct = 0

for row, actual, predicted in zip(X_test, y_test, predictions):
    if predicted == actual:
        result = "일치"
        correct += 1
    else:
        result = "오탐" if actual == 0 else "미탐"
    print(f"실패 {row[0]:2d}회  |  실제 {labels[actual]}  |  예측 {labels[predicted]}  |  {result}")

print(f"정확도  |  {correct}/{len(y_test)} = {correct / len(y_test):.0%}")
print("토의  |  정상 계정도 여러 번 실패할 수 있습니다. 추가로 어떤 정보를 확인할까요?")
