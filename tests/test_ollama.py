"""모델이나 네트워크가 필요 없는 Ollama 클라이언트 테스트."""

import importlib.util
import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

path = Path(__file__).resolve().parents[1] / "05_ollama.py"
spec = importlib.util.spec_from_file_location("lab_ollama", path)
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)


class OllamaTest(unittest.TestCase):
    def setUp(self):
        self.client = self.enterContext(patch.object(app.http.client, "HTTPConnection"))
        self.conn = self.client.return_value
        self.response = self.conn.getresponse.return_value
        self.response.status = 200
        self.out = io.StringIO()
        self.err = io.StringIO()

    def invoke(self, *args):
        with redirect_stdout(self.out), redirect_stderr(self.err):
            return app.main(list(args))

    def test_dry_run(self):
        self.assertEqual(self.invoke("--dry-run"), 0)
        self.client.assert_not_called()
        body = json.loads(self.out.getvalue())
        self.assertEqual(body["model"], "llama3.2:3b")
        self.assertIn("MAE", body["messages"][0]["content"])
        self.assertIs(body["stream"], False)

    def test_local_chat(self):
        self.response.read.return_value = '{"message":{"content":"정답은 3점"}}'.encode()
        self.assertEqual(self.invoke("--model", "test:1b", "--prompt", "값은?"), 0)
        self.client.assert_called_once_with("127.0.0.1", 11434, timeout=120)
        method, endpoint, body, headers = self.conn.request.call_args.args
        self.assertEqual((method, endpoint), ("POST", "/api/chat"))
        self.assertEqual(headers["Content-Type"], "application/json")
        self.assertEqual(json.loads(body), {
            "model": "test:1b",
            "messages": [{"role": "user", "content": "값은?"}],
            "stream": False,
        })
        self.assertEqual(self.out.getvalue().strip(), "정답은 3점")
        self.conn.close.assert_called_once()

    def test_http_errors(self):
        for status in [302, 404, 503]:
            with self.subTest(status=status):
                self.response.status = status
                self.assertEqual(self.invoke(), 1)
                self.assertIn(f"HTTP {status}", self.err.getvalue())
        self.assertEqual(self.client.call_count, 3)  # 리다이렉트를 따라가지 않음

    def test_bad_reply(self):
        for body in [b"bad", b"{}", b'{"message":{"content":"  "}}']:
            with self.subTest(body=body):
                self.response.read.return_value = body
                self.assertEqual(self.invoke(), 1)
                self.assertEqual(self.out.getvalue(), "")

    def test_connection_error(self):
        self.conn.request.side_effect = ConnectionRefusedError()
        self.assertEqual(self.invoke(), 1)
        self.assertIn("ollama list", self.err.getvalue())
        self.conn.close.assert_called_once()

    def test_timeout(self):
        self.conn.getresponse.side_effect = TimeoutError()
        self.assertEqual(self.invoke(), 1)
        self.assertIn("120초", self.err.getvalue())

    def test_invalid_input(self):
        for option, value in [("--model", "foo:cloud"), ("--prompt", "  ")]:
            with self.assertRaises(SystemExit) as exit_code:
                self.invoke(option, value)
            self.assertEqual(exit_code.exception.code, 2)
        self.client.assert_not_called()


if __name__ == "__main__":
    unittest.main()
