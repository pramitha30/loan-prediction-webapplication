from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import pickle
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "supersecretkey"

model = pickle.load(open("loan_model.pkl", "rb"))

# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect("users.db")

def create_table():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    """)
    conn.commit()
    conn.close()

create_table()

# ---------- REGISTER ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    msg = ""
    if request.method == "POST":
        username = request.form["username"]
        password = generate_password_hash(request.form["password"])

        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute("INSERT INTO users(username, password) VALUES (?,?)",
                        (username, password))
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except:
            msg = "User already exists ❌"

    return render_template("register.html", msg=msg)

# ---------- LOGIN ----------
@app.route("/", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT password FROM users WHERE username=?", (username,))
        user = cur.fetchone()
        conn.close()

        if user and check_password_hash(user[0], password):
            session["user"] = username
            return redirect(url_for("predict"))
        else:
            msg = "Invalid credentials ❌"

    return render_template("login.html", msg=msg)

# ---------- PREDICTION ----------
@app.route("/predict", methods=["GET", "POST"])
def predict():
    if "user" not in session:
        return redirect(url_for("login"))

    result = ""
    if request.method == "POST":
        income = float(request.form["income"])
        credit = float(request.form["credit"])
        loan = float(request.form["loan"])

        pred = model.predict([[income, credit, loan]])
        result = "Loan Approved ✅" if pred[0] == 1 else "Loan Rejected ❌"

    return render_template("index.html", result=result)

# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))
import os

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )

