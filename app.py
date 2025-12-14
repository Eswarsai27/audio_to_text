from flask import Flask, render_template, request, redirect, session, jsonify
import sqlite3, threading
from db import init_db
from transcriber import start_transcriber
from online import auto_sync_loop

app = Flask(__name__)
app.secret_key = "secret123"
init_db()

def get_db():
    return sqlite3.connect("transcriptions.db")

# 🔹 REGISTER
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (username, password) VALUES (?,?)",
                (username, password)
            )
            conn.commit()
            return redirect("/")
        except:
            return "Username already exists"
        finally:
            conn.close()

    return render_template("register.html")

# 🔹 LOGIN
@app.route("/", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "SELECT id FROM users WHERE username=? AND password=?",
            (username, password)
        )
        row = cur.fetchone()
        conn.close()

        if row:
            session["user_id"] = row[0]
            session["username"] = username

            threading.Thread(
                target=start_transcriber,
                args=(row[0],),
                daemon=True
            ).start()

            threading.Thread(
                target=auto_sync_loop,
                args=(row[0],),
                daemon=True
            ).start()

            return redirect("/dashboard")
        else:
            return "Invalid login"

    return render_template("login.html")

# 🔹 DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/")
    return render_template("index.html")


@app.route("/data")
def data():
    conn = sqlite3.connect("transcriptions.db")
    cur = conn.cursor()
    cur.execute("""
    SELECT timestamp, language, text FROM transcripts
    ORDER BY id DESC LIMIT 20
    """)
    rows = cur.fetchall()
    conn.close()
    return jsonify([
        {"timestamp": r[0], "language": r[1], "text": r[2]}
        for r in rows
    ])



if __name__ == "__main__":
    app.run(debug=False, use_reloader=False)
