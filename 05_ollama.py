"""실습 05. 로컬 Ollama 모델에게 예측 오차의 의미를 물어봅니다."""

import argparse
import http.client
import json
import sys

QUESTION = (
    "평균 절대 오차(MAE)를 초보자에게 한국어로 설명해 줘. "
    "실제 점수가 [70, 90]이고 예측 점수가 [72, 86]일 때 "
    "각 절대 오차와 MAE를 계산하고 단위를 적어 줘."
)


def chat(payload):
    # 같은 컴퓨터에서 실행 중인 Ollama에 직접 연결합니다.
    conn = http.client.HTTPConnection("127.0.0.1", 11434, timeout=120)
    try:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        conn.request("POST", "/api/chat", body, {"Content-Type": "application/json"})
        response = conn.getresponse()
        if response.status == 404:
            raise RuntimeError("HTTP 404. ollama list로 설치된 모델 이름을 확인하세요.")
        if response.status != 200:
            raise RuntimeError(f"HTTP {response.status}. Ollama 서비스 로그를 확인하세요.")

        # JSON 응답에서 모델이 작성한 답변만 꺼냅니다.
        data = json.loads(response.read())
        answer = data["message"]["content"]
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("모델이 빈 답변을 보냈습니다. 질문을 바꿔 보세요.")
        return answer.strip()
    finally:
        conn.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", default="llama3.2:3b", help="설치된 로컬 모델 이름")
    parser.add_argument("--prompt", default=QUESTION, help="모델에게 보낼 질문")
    parser.add_argument("--dry-run", action="store_true", help="요청 본문만 출력하고 종료")
    args = parser.parse_args(argv)
    if not args.model.strip() or "cloud" in args.model.lower():
        parser.error("ollama list에 표시되는 로컬 모델을 지정하세요.")
    if not args.prompt.strip():
        parser.error("질문을 입력하세요.")

    # stream=False로 설정하면 답변 전체를 한 번에 받습니다.
    payload = {
        "model": args.model.strip(),
        "messages": [{"role": "user", "content": args.prompt.strip()}],
        "stream": False,
    }
    if args.dry_run:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    try:
        print(chat(payload))
        return 0
    except TimeoutError:
        error = "120초 동안 응답이 없습니다. 모델 로딩과 메모리 사용량을 확인하세요."
    except (OSError, http.client.HTTPException):
        error = "로컬 Ollama 통신 오류입니다. 이 컴퓨터에서 ollama list를 실행해 보세요."
    except (ValueError, KeyError, TypeError):
        error = "응답 형식을 읽지 못했습니다. Ollama의 /api/chat 주소를 확인하세요."
    except RuntimeError as exc:
        error = str(exc)
    print(error, file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
