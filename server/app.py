#!/usr/bin/env python3
"""Request-access endpoint for the Open Perpetual Care site.

The rules and calculator are free. The calculator asks visitors who they are
first, so we know who finds it useful. Every request is appended to a durable
log and emailed to us via Postmark.

    GET  /api/health  -> {"ok": true}
    POST /api/access  -> {"ok": true}

Stdlib only, adapted from the bethfinkelstein.com form endpoint.

Config (env):
    POSTMARK_SERVER_TOKEN   required to send; without it requests are still recorded
    MAIL_FROM               verified Postmark sender
    MAIL_TO                 where requests land
    DATA_DIR                default /data
    ALLOWED_ORIGINS         comma-separated; empty = same-origin only
    PORT                    default 8080
"""
from __future__ import annotations

import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

POSTMARK_TOKEN = os.environ.get("POSTMARK_SERVER_TOKEN", "").strip()
MAIL_FROM = os.environ.get("MAIL_FROM", "no-reply@quarksoft.com").strip()
MAIL_TO = os.environ.get("MAIL_TO", "").strip()
DATA_DIR = os.environ.get("DATA_DIR", "/data")
PORT = int(os.environ.get("PORT", "8080"))
ALLOWED_ORIGINS = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()]
# Overridable so the tests can point at a local stub instead of mailing real people.
POSTMARK_URL = os.environ.get("POSTMARK_API_URL", "https://api.postmarkapp.com/email")

MAX_BODY = 16 * 1024
# Per-IP, and people share IPs (several staff in one office
# all sign up from one address). Tight limits punish exactly the people we want to hear
# from, so this is set to stop automated abuse, not to ration a family.
RATE_MAX = 20                 # submissions ...
RATE_WINDOW = 600             # ... per IP per 10 minutes
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")

# Only these keys are ever read, logged, or emailed. Anything else a client sends
# is dropped rather than reflected — the log is not a place for arbitrary input.
FIELDS = {"access": ["name", "email", "organization", "role", "states", "interests"]}
LABELS = {"name": "Name", "email": "Email", "organization": "Organization", "role": "Role",
          "states": "States", "interests": "Interested in"}
MAX_LEN = {}
DEFAULT_MAX_LEN = 300

_hits: dict[str, deque] = {}
_hits_lock = threading.Lock()
_write_lock = threading.Lock()


def _rate_ok(ip: str) -> bool:
    now = time.time()
    with _hits_lock:
        q = _hits.setdefault(ip, deque())
        while q and now - q[0] > RATE_WINDOW:
            q.popleft()
        # Bound memory: a flood from many IPs shouldn't grow this forever.
        if len(_hits) > 2048:
            for k in [k for k, v in _hits.items() if not v][:512]:
                _hits.pop(k, None)
        if len(q) >= RATE_MAX:
            return False
        q.append(now)
        return True


def _clean(kind: str, raw: dict) -> dict:
    out = {}
    for key in FIELDS[kind]:
        val = raw.get(key)
        if val is None:
            continue
        val = str(val).replace("\r\n", "\n").strip()
        if not val:
            continue
        out[key] = val[: MAX_LEN.get(key, DEFAULT_MAX_LEN)]
    return out


def _record(entry: dict) -> None:
    """Append one JSON line. The durable half — email can fail, this must not."""
    os.makedirs(DATA_DIR, exist_ok=True)
    path = os.path.join(DATA_DIR, "submissions.jsonl")
    line = json.dumps(entry, ensure_ascii=False) + "\n"
    with _write_lock:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(line)
            fh.flush()
            os.fsync(fh.fileno())


def _body(kind: str, data: dict) -> str:
    lines = [f"{LABELS.get(k, k)}: {data[k]}" for k in FIELDS[kind] if k in data]
    lines.append("")
    lines.append(f"Submitted {datetime.now(timezone.utc).astimezone().strftime('%Y-%m-%d %H:%M %Z')}")
    lines.append("via perpetualcare.quarksoft.com")
    return "\n".join(lines)


def _send(kind: str, data: dict) -> tuple[bool, str]:
    if not POSTMARK_TOKEN or not MAIL_TO:
        return False, "email not configured"

    subject = f"Open Perpetual Care access: {data.get('name', 'someone')}, {data.get('organization', '')}"
    if data.get("interests"):
        subject += f" (wants {data['interests']})"

    payload = {
        "From": MAIL_FROM,
        "To": MAIL_TO,
        "Subject": subject,
        "TextBody": _body(kind, data),
        "MessageStream": "outbound",
    }
    # Replying reaches the requester.
    if EMAIL_RE.match(data.get("email", "")):
        payload["ReplyTo"] = data["email"]

    req = urllib.request.Request(
        POSTMARK_URL,
        data=json.dumps(payload).encode(),
        method="POST",
    )
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    req.add_header("X-Postmark-Server-Token", POSTMARK_TOKEN)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status < 300, f"HTTP {resp.status}"
    except urllib.error.HTTPError as e:
        # Postmark's error text can echo the payload; never log the token itself.
        return False, f"HTTP {e.code}: {e.read().decode(errors='replace')[:200]}"
    except Exception as e:  # network, DNS, timeout
        return False, f"{type(e).__name__}: {e}"


class Handler(BaseHTTPRequestHandler):
    server_version = "opc-access"
    sys_version = ""

    def log_message(self, fmt, *args):  # keep stdout to our own structured lines
        pass

    def _log(self, **kw):
        print(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), **kw}), flush=True)

    def _client_ip(self) -> str:
        fwd = self.headers.get("X-Forwarded-For", "")
        return (fwd.split(",")[0].strip() if fwd else self.client_address[0]) or "?"

    def _reply(self, code: int, obj: dict):
        raw = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        origin = self.headers.get("Origin", "")
        if origin and origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if urllib.parse.urlparse(self.path).path in ("/api/health", "/health"):
            self._reply(200, {"ok": True})
        else:
            self._reply(404, {"ok": False, "error": "not found"})

    def do_OPTIONS(self):
        self.send_response(204)
        origin = self.headers.get("Origin", "")
        if origin and origin in ALLOWED_ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Vary", "Origin")
        self.end_headers()

    def do_POST(self):
        if urllib.parse.urlparse(self.path).path != "/api/access":
            return self._reply(404, {"ok": False, "error": "not found"})

        ip = self._client_ip()
        if not _rate_ok(ip):
            self._log(event="rate_limited", ip=ip)
            return self._reply(429, {"ok": False, "error": "Too many submissions. Please try again shortly."})

        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            # Drain first: replying without consuming the body leaves the client
            # writing into a closed socket and it sees a connection reset rather
            # than our error. Cap the drain so this can't be used to make us read
            # an unbounded stream.
            remaining = min(length, MAX_BODY * 4)
            while remaining > 0:
                chunk = self.rfile.read(min(65536, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
            return self._reply(413, {"ok": False, "error": "That's too long to send — please shorten it."})

        raw = self.rfile.read(length)
        ctype = (self.headers.get("Content-Type") or "").split(";")[0].strip()
        try:
            if ctype == "application/json":
                parsed = json.loads(raw.decode("utf-8"))
            else:
                parsed = {k: v[0] for k, v in urllib.parse.parse_qs(raw.decode("utf-8")).items()}
        except Exception:
            return self._reply(400, {"ok": False, "error": "Could not read that submission."})
        if not isinstance(parsed, dict):
            return self._reply(400, {"ok": False, "error": "Could not read that submission."})

        # Honeypot: bots fill it, people never see it. Answer 200 so they don't retune.
        if str(parsed.get("website", "")).strip():
            self._log(event="honeypot", ip=ip)
            return self._reply(200, {"ok": True})

        kind = "access"

        data = _clean(kind, parsed)
        if not data.get("name"):
            return self._reply(400, {"ok": False, "error": "Please include your name."})
        if not EMAIL_RE.match(data.get("email", "")):
            return self._reply(400, {"ok": False, "error": "That email address looks incomplete."})
        if not data.get("organization"):
            return self._reply(400, {"ok": False, "error": "Please include your organization."})

        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "type": kind,
            "ip": ip,
            **data,
        }

        # Record FIRST. If Postmark is down or misconfigured the submission is still
        # captured — losing an request to a mail outage would be the worst failure here.
        try:
            _record(entry)
            recorded = True
        except Exception as e:
            # But the log failing must NOT also swallow the email. An unwritable
            # /data used to return 500 here and never call _send, so every visitor
            # got an error and the host got nothing — belt AND braces gone at once.
            recorded = False
            self._log(event="record_failed", err=f"{type(e).__name__}: {e}")

        sent, detail = _send(kind, data)
        self._log(event="submission", type=kind, ip=ip, recorded=recorded, emailed=sent, detail=detail)

        # Only tell the visitor to try again if BOTH halves failed — otherwise their
        # request is somewhere a human will see it.
        if not recorded and not sent:
            return self._reply(500, {"ok": False, "error": "Sorry — that didn't save. Please try again."})
        return self._reply(200, {"ok": True})


def main():
    if not MAIL_TO:
        print("WARNING: MAIL_TO unset — submissions will be recorded but not emailed", file=sys.stderr)
    if not POSTMARK_TOKEN:
        print("WARNING: POSTMARK_SERVER_TOKEN unset — submissions will be recorded but not emailed", file=sys.stderr)
    os.makedirs(DATA_DIR, exist_ok=True)
    srv = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    srv.daemon_threads = True
    print(json.dumps({"event": "listening", "port": PORT, "data_dir": DATA_DIR}), flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
