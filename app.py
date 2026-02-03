from flask import Flask, render_template, request, redirect, session, send_file
import sqlite3
import pandas as pd

app = Flask(__name__)
app.secret_key = "secret123"


def get_db():
    return sqlite3.connect("crm.db")


def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS leads(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT
        )
    """)
    conn.commit()
    conn.close()


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == "admin" and password == "admin":
            session["user"] = username
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid Login")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    search = request.args.get("search")

    conn = get_db()
    cur = conn.cursor()

    if search:
        cur.execute("SELECT * FROM leads WHERE name LIKE ?", ('%' + search + '%',))
    else:
        cur.execute("SELECT * FROM leads")

    leads = cur.fetchall()
    conn.close()

    return render_template("dashboard.html", leads=leads)


@app.route("/add", methods=["GET", "POST"])
def add_lead():
    if "user" not in session:
        return redirect("/")

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")

        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO leads(name,email,phone) VALUES (?,?,?)",
                    (name, email, phone))
        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_lead.html")


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_lead(id):
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    cur = conn.cursor()

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")

        cur.execute("UPDATE leads SET name=?,email=?,phone=? WHERE id=?",
                    (name, email, phone, id))
        conn.commit()
        conn.close()

        return redirect("/dashboard")

    cur.execute("SELECT * FROM leads WHERE id=?", (id,))
    lead = cur.fetchone()
    conn.close()

    return render_template("edit.html", lead=lead)


@app.route("/delete/<int:id>")
def delete_lead(id):
    if "user" not in session:
        return redirect("/")

    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM leads WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect("/dashboard")


@app.route("/export")
def export_excel():
    conn = get_db()
    df = pd.read_sql_query("SELECT * FROM leads", conn)
    file = "leads.xlsx"
    df.to_excel(file, index=False)
    conn.close()

    return send_file(file, as_attachment=True)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    init_db()
    app.run(debug=True)