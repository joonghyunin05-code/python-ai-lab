# Python + AI 기초 실습

공부 시간이 6시간이면 시험 점수를 몇 점으로 예상할 수 있을까요? 가상 데이터로 직선을 학습하고, 이 방법이 학습 데이터의 평균 점수를 대입하는 방법보다 얼마나 정확한지 비교합니다.

먼저 이 폴더의 [Python_AI_Guide.html](Python_AI_Guide.html)을 브라우저에서 여세요. 슬라이더와 두 가지 예측 방식, 퀴즈가 있습니다. 브라우저는 원본 데이터 기준으로 동작합니다. CSV 파일을 수정했다면 Python 예제를 다시 실행해 달라진 결과를 확인하세요.

## 1. RHEL 9.9와 Python 3.12 준비

ZIP을 일반 사용자 홈에 복사했다면 처음 한 번 아래 명령으로 준비합니다. 이미 폴더를 풀었다면 압축 해제 단계는 건너뜁니다.

```bash
sudo dnf install -y python3.12 python3.12-pip unzip
cd ~
unzip Python_AI_Lab.zip
cd python-ai-lab
python3.12 -m venv .venv
source .venv/bin/activate
python --version
python -c "import sys; print(sys.executable); print(sys.prefix != sys.base_prefix)"
```

마지막 줄이 True인지 확인합니다. 이후 새 터미널에서는 다음 두 줄로 다시 시작합니다.

```bash
cd ~/python-ai-lab
source .venv/bin/activate
```

## 2. 기본 실습

Python 3.12와 압축을 푼 예제 파일만 사용합니다. 추가 패키지, GPU, 인터넷 연결이 필요하지 않습니다.

```bash
python 01_basics.py
python 02_data.py
python 03_regression.py --hours 6
python 03_regression.py --hours 7.5
```

| 예제 | 배울 내용 | 기대 결과 |
| --- | --- | --- |
| 01 | 리스트, 반복문, 함수, 조건문 | 총점 240점, 평균 80점, 목표 달성 |
| 02 | CSV, 문자열을 수로 변환, 평균 | 학습 20건, 평균 점수 67.5점 |
| 03 | 단순 선형회귀와 평균 절대 오차 | 6시간에 70점, 7.5시간에 77.5점 |

학습 파일은 [train.csv](data/train.csv), 평가 파일은 [test.csv](data/test.csv)입니다. 두 파일에 모두 hours(공부 시간)와 score(시험 점수)가 있습니다. lab_io.py는 CSV를 읽고 입력 시간의 범위를 확인합니다.

원본 데이터의 예측식은 **5 × 공부 시간 + 40**입니다. 평가용 다섯 사례의 절대 오차는 3, 2, 5, 1, 4점입니다. 평균 절대 오차(MAE)는 3점입니다. 학습 평균 67.5점으로만 예측하면 MAE는 11.30점입니다. 인과관계나 실제 학생의 성취를 판단할 수 있는 자료가 아닙니다.

## 3. 선택 실습 A · scikit-learn과 그래프

활성화된 가상환경에서 실행합니다. 일반 설치에는 requirements.txt를 사용합니다. requirements-tested.txt는 별도 가상환경에서 테스트에 사용한 의존 패키지 전체 버전 목록입니다.

```bash
python -m pip install --only-binary=:all: -r requirements.txt
python -m pip check
python 04_sklearn.py --hours 6
cat output/metrics.json
cat output/predictions.csv
python bonus_logs.py
```

04는 실행할 때마다 output/ 아래의 metrics.json, predictions.csv, regression.png를 갱신합니다. 예시 결과는 [expected](expected/)에 있습니다. 보안 응용 예제는 가상 로그인 기록을 분류하고 오탐 1건을 보여줍니다. 실제 계정이나 방화벽을 변경하지 않습니다.

Host-Only VM에서는 같은 RHEL 버전, CPU 아키텍처, Python 3.12 환경을 갖춘 인터넷 연결 장비에서 아래 첫 명령을 실행하세요. wheelhouse 폴더를 프로젝트 폴더로 옮긴 뒤 두 번째 명령은 대상 VM에서 실행합니다.

```bash
# 인터넷 연결 장비
python -m pip download --only-binary=:all: -r requirements.txt -d wheelhouse

# 실습 VM
python -m pip install --no-index --find-links=wheelhouse -r requirements.txt
```

## 4. 선택 실습 B · Ollama

요청 미리 보기에는 Ollama가 필요하지 않습니다.

```bash
python 05_ollama.py --dry-run
```

실제 답변을 받으려면 Python과 같은 컴퓨터에서 [Ollama](https://docs.ollama.com/linux)를 실행하세요. [llama3.2:3b](https://ollama.com/library/llama3.2:3b)가 준비되어 있으면 pull을 건너뜁니다. 다른 로컬 모델은 --model 옵션에 ollama list의 이름을 입력합니다.

```bash
ollama list
ollama pull llama3.2:3b
python 05_ollama.py
python 05_ollama.py --model llama3.2:3b --prompt "선형회귀를 두 문장으로 설명해 줘."
```

기본 질문은 두 사례를 따로 검산하는 문제입니다. 실제 점수 [70, 90]과 예측 [72, 86]의 절대 오차는 2점과 4점이며 MAE는 3점입니다. 모델의 답변을 아래 계산과 비교하세요.

```bash
python -c "print((abs(70-72) + abs(90-86)) / 2)"
```

## 5. 점검과 종료

```bash
python -m unittest discover -s tests -v
deactivate
```

원본 기준 기본 환경은 12개 통과와 2개 건너뜀, 04용 패키지 설치 후에는 14개 통과가 정상입니다. Ollama 관련 테스트는 모의 응답을 사용합니다. 테스트는 사용자의 output 폴더를 덮어쓰지 않습니다.

## 참고 자료

- [RHEL 9 Python 설치와 사용](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/installing_and_using_dynamic_programming_languages/assembly_installing-and-using-python_installing-and-using-dynamic-programming-languages)
- [Python 표준 라이브러리의 선형회귀](https://docs.python.org/3.12/library/statistics.html#statistics.linear_regression)
- [scikit-learn의 평균 절대 오차](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.mean_absolute_error.html)
- [Ollama Chat API](https://docs.ollama.com/api/chat)
