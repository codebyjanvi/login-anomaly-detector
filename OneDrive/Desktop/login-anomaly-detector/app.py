from flask import Flask, render_template, request, redirect
from utils.db import connect_db, create_tables
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)

create_tables()

# Get IP
def get_ip():
    return request.remote_addr

# Detect anomaly
def detect_risk(username, ip):
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM login_logs WHERE username=?", (username,))
    logs = cur.fetchall()

    # Last 5 attempts only
    recent_logs = logs[-5:]
    failed_attempts = sum(1 for log in recent_logs if log["success"] == 0)

    # Known IPs
    known_ips = set(log["ip"] for log in logs)
    new_ip = len(known_ips) > 0 and ip not in known_ips

    # Odd time check
    hour = datetime.now().hour
    odd_time = hour < 6 or hour > 23

    conn.close()

    if failed_attempts > 3:
        return "HIGH RISK"
    elif new_ip or odd_time:
        return "MEDIUM RISK"
    else:
        return "LOW RISK"


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = connect_db()
        cur = conn.cursor()

        # Get user
        cur.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cur.fetchone()

        # Check password
        if user and check_password_hash(user["password"], password):
            success = 1
        else:
            success = 0

        ip = get_ip()
        time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        risk = detect_risk(username, ip)

        # 🚨 Block HIGH RISK
        if risk == "HIGH RISK":
            success = 0

        # Save log
        cur.execute("""
            INSERT INTO login_logs (username, ip, login_time, success, risk)
            VALUES (?, ?, ?, ?, ?)
        """, (username, ip, time, success, risk))

        conn.commit()
        conn.close()

        return render_template(
            "index.html",
            message=f"{'Blocked!' if risk=='HIGH RISK' else 'Login Attempt'} | Risk: {risk}"
        )

    return render_template("index.html")


@app.route("/register", methods=["POST"])
def register():
    username = request.form["username"]
    password = request.form["password"]

    hashed_password = generate_password_hash(password)

    conn = connect_db()
    cur = conn.cursor()

    try:
        cur.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_password)
        )
        conn.commit()
    except:
        return "User already exists"

    conn.close()
    return redirect("/")


@app.route("/dashboard")
def dashboard():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("SELECT * FROM login_logs ORDER BY id DESC")
    logs = cur.fetchall()

    conn.close()
    return render_template("dashboard.html", logs=logs)


if __name__ == "__main__":
    app.run(debug=True)