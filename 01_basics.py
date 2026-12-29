"""01. 리스트에 점수 세 개를 담고 직접 정한 기준으로 결과를 출력합니다."""


def average(scores):
    return sum(scores) / len(scores)


scores = [80, 90, 70]
for number, score in enumerate(scores, start=1):
    print(f"과목 {number}  |  {score}점")

mean_score = average(scores)
print(f"총점 {sum(scores)}점  |  평균 {mean_score:.1f}점")
if mean_score >= 80:
    print("결과  |  목표 달성")
else:
    print("결과  |  추가 학습")
