"""Local classroom demo. Run with python3 server.py."""
import hashlib
import hmac
import json
import re
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HOST = "127.0.0.1:8000"
LOCAL_HOSTS = {HOST, "localhost:8000"}
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE students (email TEXT PRIMARY KEY, name TEXT, salt BLOB, digest BLOB)")


def derive(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def register(email, name, password):
    salt = secrets.token_bytes(16)
    with db:
        db.execute("INSERT INTO students VALUES (?, ?, ?, ?)",
                   (email, name, salt, derive(password, salt)))


register("student@example.com", "student", "Sprint1!")


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, data, kind="application/json"):
        body = json.dumps(data).encode() if kind == "application/json" else data
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path not in ("/", "/index.html") or self.headers.get("Host") not in LOCAL_HOSTS:
            return self.reply(404, {})
        self.reply(200, Path(__file__).with_name("index.html").read_bytes(),
                   "text/html; charset=utf-8")

    def do_POST(self):
        origin = "http://" + self.headers.get("Host", "")
        if (self.headers.get("Host") not in LOCAL_HOSTS or
                self.headers.get("Origin", origin) != origin or
                self.headers.get_content_type() != "application/json"):
            return self.reply(403, {"error": "Use the local student portal."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                raise ValueError
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict) or any(
                    not isinstance(v, str) for v in data.values()):
                raise ValueError
            email = data.get("email", "").strip().lower()
            password = data.get("password", "")
            name = data.get("name", "").strip()
            if (len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
                    or not 1 <= len(password) <= 128):
                raise ValueError
            (email + password + name).encode()
        except (ValueError, RecursionError):
            return self.reply(400, {"error": "Check your email and password."})
        if self.path == "/register":
            if not 1 <= len(name) <= 80 or len(password.strip()) < 8:
                return self.reply(400, {"error": "Enter a name and at least 8 password characters excluding surrounding spaces."})
            try:
                register(email, name, password)
            except sqlite3.IntegrityError:
                return self.reply(409, {"error": "Email already registered. Sign in instead."})
            return self.reply(201, {})
        if self.path == "/login":
            row = db.execute("SELECT name, salt, digest FROM students WHERE email = ?",
                             (email,)).fetchone()
            if row and hmac.compare_digest(derive(password, row[1]), row[2]):
                return self.reply(200, {"name": row[0]})
            return self.reply(401, {"error": "Incorrect email or password."})
        self.reply(404, {})


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 8000), Handler) as server:
        print("Open http://localhost:8000 or http://" + HOST + "  |  Ctrl+C clears all registrations.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
