
import os
import sqlite3
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "local-development-key")

# Use a persistent data directory on Azure.
# Locally, use the project instance directory.
if os.environ.get("DATABASE_PATH"):
    DATABASE = Path(os.environ["DATABASE_PATH"])
else:
    DATABASE = Path(app.instance_path) / "students.db"

DATABASE.parent.mkdir(parents=True, exist_ok=True)


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                department TEXT NOT NULL
            )
        """)


@app.route("/")
def home():
    with get_db() as connection:
        students = connection.execute(
            "SELECT * FROM students ORDER BY id DESC"
        ).fetchall()

    return render_template("index.html", students=students)


@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()

        if not name or not email or not department:
            flash("Please complete all fields.", "error")
            return redirect(url_for("add_student"))

        with get_db() as connection:
            connection.execute(
                "INSERT INTO students (name, email, department) VALUES (?, ?, ?)",
                (name, email, department)
            )

        flash("Student added successfully!", "success")
        return redirect(url_for("home"))

    return render_template("add_student.html")


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    with get_db() as connection:
        connection.execute(
            "DELETE FROM students WHERE id = ?",
            (student_id,)
        )

    flash("Student deleted successfully.", "success")
    return redirect(url_for("home"))


initialize_database()

if __name__ == "__main__":
    app.run(debug=True)
