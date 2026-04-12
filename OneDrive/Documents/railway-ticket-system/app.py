from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/admin')
def admin():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM tickets")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM tickets WHERE is_used=1")
    used = cursor.fetchone()[0]

    fraud = used  # reused tickets = fraud

    cursor.execute("SELECT * FROM tickets")
    tickets = cursor.fetchall()

    return render_template('admin.html', tickets=tickets, total=total, used=used, fraud=fraud)
@app.route('/scan')
def scan():
    return render_template('scan.html')

@app.route('/result')
def result():
    return render_template('result.html')

@app.route('/verify_ticket', methods=['POST'])
def verify_ticket():
    data = request.get_json()
    ticket_id = data.get("ticket")

    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM tickets WHERE ticket_id=?", (ticket_id,))
    ticket = cursor.fetchone()

    if ticket:
        # 🚨 CHECK IF ALREADY USED
        if ticket["is_used"] == 1:
            return jsonify({
                "status": "fraud",
                "message": "Ticket already used!",
                "fine": 1000
            })

        # ✅ MARK AS USED
        cursor.execute("UPDATE tickets SET is_used=1 WHERE ticket_id=?", (ticket_id,))
        conn.commit()

        return jsonify({
    "status": "valid",
    "name": ticket["name"],
    "seat": ticket["seat"],
    "pnr": ticket["pnr"],
    "train": ticket["train"],
    "source": ticket["source"],
    "destination": ticket["destination"],
    "date": ticket["date"]
})

    else:
        return jsonify({
            "status": "invalid",
            "fine": 500
        })

if __name__ == '__main__':
    app.run(debug=True)