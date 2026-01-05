from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
from datetime import datetime

app = Flask(__name__)
app.secret_key = "college_secret"

# ---------- Database ----------
def get_db():
    conn = sqlite3.connect("database.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS announcements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            category TEXT,
            message TEXT,
            date TEXT
        )
    """)
    return conn

# ---------- Login ----------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["role"] = "admin"
            flash("Login Successful!", "success")
            return redirect("/admin")

        elif username == "student" and password == "student123":
            session["role"] = "student"
            flash("Login Successful!", "success")
            return redirect("/student")

        else:
            flash("Invalid Username or Password", "error")

    return render_template("login.html")

# ---------- Admin ----------
@app.route("/admin", methods=["GET", "POST"])
def admin():
    if session.get("role") != "admin":
        return redirect("/")

    if request.method == "POST":
        title = request.form["title"]
        category = request.form["category"]
        message = request.form["message"]
        date = datetime.now().strftime("%d %b %Y")

        conn = get_db()
        conn.execute(
            "INSERT INTO announcements (title, category, message, date) VALUES (?, ?, ?, ?)",
            (title, category, message, date)
        )
        conn.commit()
        conn.close()

        flash("Your new announcement has been received!", "success")
        return redirect("/admin")

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM announcements ORDER BY id DESC")
    data = cur.fetchall()
    conn.close()

    return render_template("admin.html", announcements=data)

# ---------- Student ----------
@app.route("/student")
def student():
    if session.get("role") != "student":
        return redirect("/")

    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM announcements ORDER BY id DESC")
    data = cur.fetchall()
    conn.close()

    return render_template("student.html", announcements=data)

# ---------- Logout ----------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
