from datetime import date, datetime
from pathlib import Path
import sqlite3

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "campusos.db"

app = Flask(__name__)
app.secret_key = "change-this-before-deploying"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_db() as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                course TEXT DEFAULT '',
                due_date TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'Medium',
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course TEXT NOT NULL UNIQUE,
                attended INTEGER NOT NULL DEFAULT 0,
                total INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS timetable (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                day TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                course TEXT NOT NULL,
                room TEXT DEFAULT ''
            );
        """)
        count = db.execute("SELECT COUNT(*) FROM attendance").fetchone()[0]
        if count == 0:
            db.executemany(
                "INSERT INTO attendance(course, attended, total) VALUES (?, ?, ?)",
                [
                    ("Engineering Mathematics", 18, 22),
                    ("Programming Fundamentals", 20, 22),
                    ("Digital Logic", 16, 20),
                    ("Web Development", 19, 21),
                ],
            )
        count = db.execute("SELECT COUNT(*) FROM timetable").fetchone()[0]
        if count == 0:
            db.executemany(
                "INSERT INTO timetable(day, start_time, end_time, course, room) VALUES (?, ?, ?, ?, ?)",
                [
                    ("Monday", "09:00", "10:00", "Engineering Mathematics", "C-204"),
                    ("Monday", "10:15", "11:15", "Programming Fundamentals", "Lab 3"),
                    ("Tuesday", "11:30", "12:30", "Digital Logic", "B-108"),
                    ("Wednesday", "09:00", "10:00", "Web Development", "C-301"),
                    ("Thursday", "13:00", "14:00", "Engineering Mathematics", "C-204"),
                    ("Friday", "10:15", "11:15", "Programming Fundamentals", "Lab 3"),
                ],
            )


def dashboard_stats(db):
    today = date.today().isoformat()
    total_tasks = db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    completed = db.execute("SELECT COUNT(*) FROM tasks WHERE status='Completed'").fetchone()[0]
    pending = total_tasks - completed
    overdue = db.execute(
        "SELECT COUNT(*) FROM tasks WHERE status!='Completed' AND due_date < ?", (today,)
    ).fetchone()[0]
    rows = db.execute("SELECT attended, total FROM attendance").fetchall()
    attended = sum(row["attended"] for row in rows)
    total = sum(row["total"] for row in rows)
    attendance_pct = round((attended / total) * 100) if total else 0
    return {
        "total_tasks": total_tasks,
        "completed": completed,
        "pending": pending,
        "overdue": overdue,
        "attendance": attendance_pct,
    }


@app.route("/")
def index():
    with get_db() as db:
        stats = dashboard_stats(db)
        tasks = db.execute(
            """SELECT * FROM tasks
               ORDER BY CASE priority WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END,
                        due_date ASC LIMIT 8"""
        ).fetchall()
        attendance = db.execute("SELECT * FROM attendance ORDER BY course").fetchall()
        timetable = db.execute(
            """SELECT * FROM timetable
               ORDER BY CASE day
                 WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2 WHEN 'Wednesday' THEN 3
                 WHEN 'Thursday' THEN 4 WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6 ELSE 7 END,
                 start_time"""
        ).fetchall()
    return render_template(
        "index.html",
        stats=stats,
        tasks=tasks,
        attendance=attendance,
        timetable=timetable,
        today=date.today().strftime("%A, %d %B %Y"),
    )


@app.post("/tasks")
def add_task():
    title = request.form.get("title", "").strip()
    course = request.form.get("course", "").strip()
    due_date = request.form.get("due_date", "").strip()
    priority = request.form.get("priority", "Medium")
    if not title or not due_date:
        flash("Task title and due date are required.", "error")
        return redirect(url_for("index"))
    if priority not in {"Low", "Medium", "High"}:
        priority = "Medium"
    with get_db() as db:
        db.execute(
            """INSERT INTO tasks(title, course, due_date, priority, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (title, course, due_date, priority, datetime.now().isoformat(timespec="seconds")),
        )
    flash("Task added to your planner.", "success")
    return redirect(url_for("index"))


@app.post("/tasks/<int:task_id>/toggle")
def toggle_task(task_id):
    with get_db() as db:
        task = db.execute("SELECT status FROM tasks WHERE id=?", (task_id,)).fetchone()
        if task:
            new_status = "Pending" if task["status"] == "Completed" else "Completed"
            db.execute("UPDATE tasks SET status=? WHERE id=?", (new_status, task_id))
    return redirect(url_for("index"))


@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    with get_db() as db:
        db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    flash("Task deleted.", "success")
    return redirect(url_for("index"))


@app.post("/attendance/<int:course_id>")
def update_attendance(course_id):
    action = request.form.get("action")
    with get_db() as db:
        course = db.execute("SELECT * FROM attendance WHERE id=?", (course_id,)).fetchone()
        if course:
            attended, total = course["attended"], course["total"]
            if action == "attended":
                attended += 1
                total += 1
            elif action == "missed":
                total += 1
            elif action == "undo" and total > 0:
                total -= 1
                if attended > total:
                    attended = total
            db.execute(
                "UPDATE attendance SET attended=?, total=? WHERE id=?",
                (attended, total, course_id),
            )
    return redirect(url_for("index"))


@app.post("/attendance")
def add_course():
    course = request.form.get("course", "").strip()
    if course:
        try:
            with get_db() as db:
                db.execute("INSERT INTO attendance(course) VALUES (?)", (course,))
            flash("Course added to attendance tracker.", "success")
        except sqlite3.IntegrityError:
            flash("That course already exists.", "error")
    return redirect(url_for("index"))


@app.get("/api/summary")
def api_summary():
    with get_db() as db:
        return jsonify(dashboard_stats(db))


@app.get("/health")
def health():
    return jsonify({"status": "ok", "app": "CampusOS"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="127.0.0.1", port=5000)
