"""Request-access endpoint: real server on loopback, Postmark stubbed."""
import http.server
import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

import pytest

APP = Path(__file__).resolve().parents[1] / "server" / "app.py"


def _port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


class Stub(http.server.BaseHTTPRequestHandler):
    got = []
    def log_message(self, *a): pass
    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        Stub.got.append((self.headers.get("X-Postmark-Server-Token"), json.loads(self.rfile.read(n))))
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(b'{"ErrorCode":0}')


@pytest.fixture(scope="module")
def srv(tmp_path_factory):
    data = tmp_path_factory.mktemp("data")
    sp = _port()
    stub = http.server.ThreadingHTTPServer(("127.0.0.1", sp), Stub)
    threading.Thread(target=stub.serve_forever, daemon=True).start()
    port = _port()
    env = dict(os.environ, PORT=str(port), DATA_DIR=str(data), POSTMARK_SERVER_TOKEN="test-token",
               MAIL_TO="leads@example.org", POSTMARK_API_URL=f"http://127.0.0.1:{sp}/email")
    p = subprocess.Popen([sys.executable, str(APP)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    for _ in range(50):
        try:
            urllib.request.urlopen(base + "/api/health", timeout=1); break
        except Exception:
            time.sleep(0.1)
    yield base, data
    p.kill(); p.wait(); stub.shutdown()


def post(base, body):
    req = urllib.request.Request(base + "/api/access", data=json.dumps(body).encode(), method="POST",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


GOOD = {"name": "Pat Doe", "email": "pat@example.org", "organization": "Green Hill Cemetery",
        "role": "Cemetery operator or manager", "states": "NY", "interests": "alerts, calendar"}


def test_records_and_emails(srv):
    base, data = srv
    Stub.got.clear()
    assert post(base, {**GOOD, "extra": "<script>"}) == (200, {"ok": True})
    rows = [json.loads(l) for l in (data / "submissions.jsonl").read_text().splitlines()]
    assert rows[-1]["organization"] == "Green Hill Cemetery" and "extra" not in rows[-1]
    token, mail = Stub.got[-1]
    assert token == "test-token" and mail["To"] == "leads@example.org" and mail["ReplyTo"] == "pat@example.org"
    assert "Green Hill Cemetery" in mail["Subject"] and "alerts" in mail["Subject"]


@pytest.mark.parametrize("bad,code", [({"email": "x"}, 400), ({"organization": ""}, 400), ({"name": ""}, 400)])
def test_rejects_incomplete(srv, bad, code):
    assert post(srv[0], {**GOOD, **bad})[0] == code


def test_honeypot_is_silent(srv):
    base, data = srv
    before = (data / "submissions.jsonl").read_text()
    assert post(base, {**GOOD, "website": "spam.example"}) == (200, {"ok": True})
    assert (data / "submissions.jsonl").read_text() == before


def test_wrong_path_404(srv):
    req = urllib.request.Request(srv[0] + "/api/contact", data=b"{}", method="POST", headers={"Content-Type": "application/json"})
    with pytest.raises(urllib.error.HTTPError) as e:
        urllib.request.urlopen(req, timeout=5)
    assert e.value.code == 404
