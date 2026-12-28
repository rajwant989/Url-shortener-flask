import sqlite3
import string
import random
from flask import Flask, request, jsonify, redirect, render_template

app = Flask(__name__)
DB_NAME = "urls.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code TEXT UNIQUE NOT NULL,
            long_url TEXT NOT NULL,
            clicks INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_short_code ON urls(short_code)")
    conn.commit()
    conn.close()

def generate_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/shorten", methods=["POST"])
def shorten_url():
    data = request.get_json() or {}
    long_url = data.get("url", "").strip()

    if not long_url:
        return jsonify({"error": "URL khali nahi ho sakta"}), 400
    if not long_url.startswith(("http://", "https://")):
        long_url = "https://" + long_url

    conn = get_db()
    existing = conn.execute("SELECT short_code FROM urls WHERE long_url = ?", (long_url,)).fetchone()
    if existing:
        short_code = existing["short_code"]
    else:
        short_code = generate_code()
        while conn.execute("SELECT 1 FROM urls WHERE short_code = ?", (short_code,)).fetchone():
            short_code = generate_code()
        conn.execute("INSERT INTO urls (short_code, long_url) VALUES (?, ?)", (short_code, long_url))
        conn.commit()
    conn.close()

    short_url = request.host_url + short_code
    return jsonify({"short_code": short_code, "short_url": short_url, "long_url": long_url})

@app.route("/api/urls", methods=["GET"])
def get_all_urls():
    codes_param = request.args.get("codes", "").strip()
    if not codes_param:
        return jsonify([])

    codes = [c.strip() for c in codes_param.split(",") if c.strip()]
    if not codes:
        return jsonify([])

    placeholders = ",".join(["?"] * len(codes))
    conn = get_db()
    rows = conn.execute(
        f"SELECT short_code, long_url, clicks, created_at FROM urls WHERE short_code IN ({placeholders}) ORDER BY id DESC",
        codes
    ).fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])

@app.route("/<short_code>")
def redirect_to_url(short_code):
    conn = get_db()
    row = conn.execute("SELECT long_url FROM urls WHERE short_code = ?", (short_code,)).fetchone()
    if not row:
        conn.close()
        return "404 - Short URL not found", 404

    conn.execute("UPDATE urls SET clicks = clicks + 1 WHERE short_code = ?", (short_code,))
    conn.commit()
    conn.close()
    return redirect(row["long_url"], code=302)

init_db()

if __name__ == "__main__":
    app.run(debug=True)
