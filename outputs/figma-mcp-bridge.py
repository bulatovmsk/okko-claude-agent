#!/usr/bin/env python3
"""HTTP-мост к удалённому Figma MCP (mcp.figma.com/mcp) с OAuth-токеном из Keychain.

Токен получен клиентом Codex CLI ("codex mcp login figma") и хранится в
Keychain "Codex MCP Credentials" (acct figma|<hash>). refresh_token доступен
для продления; access_token живёт ~90 дней.

Запуск:  python3 figma-mcp-bridge.py [port]   (по умолчанию 3939)
POST /rpc    — JSON-RPC запрос в Figma MCP; ответ как SSE "data:" строка
GET  /status — состояние последней ошибки
"""
import json
import subprocess
import sys
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

URL = "https://mcp.figma.com/mcp"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 3939
CALL_TIMEOUT = 1800

_state = {"session_id": None, "last_error": None}


def get_token():
    raw = subprocess.run(
        ["security", "find-generic-password", "-s", "Codex MCP Credentials", "-w"],
        capture_output=True, text=True, check=True,
    ).stdout
    d = json.loads(raw)
    return d["token_response"]["access_token"]


def rpc(req):
    token = get_token()
    body = json.dumps(req).encode()
    r = urllib.request.Request(URL, data=body, method="POST")
    r.add_header("Content-Type", "application/json")
    r.add_header("Accept", "application/json, text/event-stream")
    r.add_header("Authorization", f"Bearer {token}")
    if _state["session_id"]:
        r.add_header("mcp-session-id", _state["session_id"])
    try:
        with urllib.request.urlopen(r, timeout=CALL_TIMEOUT) as resp:
            sid = resp.headers.get("mcp-session-id")
            if sid:
                _state["session_id"] = sid
            text = resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        _state["last_error"] = f"HTTP {e.code}: {e.read()[:500]!r}"
        return {"error": _state["last_error"]}
    except Exception as e:  # noqa: BLE001
        _state["last_error"] = repr(e)
        return {"error": repr(e)}
    # ответ либо plain JSON, либо SSE
    for line in text.splitlines():
        if line.startswith("data:"):
            return json.loads(line[5:])
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"error": "unparseable response", "raw_head": text[:500]}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(length) or b"{}")
        result = rpc(req)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(result, ensure_ascii=False).encode())

    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(_state).encode())

    def log_message(self, *args):
        pass


print(f"bridge on :{PORT} -> {URL}", flush=True)
ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
