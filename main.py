import os
import sqlite3
from datetime import datetime

from flask import Flask, abort, flash, g, redirect, render_template, request, url_for


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-key-change-me")
app.config["DATABASE"] = os.environ.get(
    "TODO_DATABASE", os.path.join(app.instance_path, "todos.sqlite3")
)
os.makedirs(app.instance_path, exist_ok=True)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        """CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )"""
    )
    db.commit()


@app.before_request
def reject_cross_site_posts():
    # Browsers set Sec-Fetch-Site themselves; page scripts can't forge it.
    site = request.headers.get("Sec-Fetch-Site", "same-origin")
    if request.method == "POST" and site not in {"same-origin", "none"}:
        abort(403)


@app.before_request
def ensure_database():
    init_db()


@app.get("/")
def index():
    view = request.args.get("view", "all")
    if view not in {"all", "active", "completed"}:
        view = "all"
    conditions = {"all": "", "active": "WHERE completed = 0", "completed": "WHERE completed = 1"}
    todos = get_db().execute(
        f"SELECT * FROM todos {conditions[view]} ORDER BY completed ASC, id DESC"
    ).fetchall()
    stats = get_db().execute(
        "SELECT COUNT(*) AS total, SUM(CASE WHEN completed = 0 THEN 1 ELSE 0 END) AS active "
        "FROM todos"
    ).fetchone()
    return render_template("index.html", todos=todos, view=view,
                           total=stats["total"], active=stats["active"] or 0)


@app.post("/todos")
def add_todo():
    title = request.form.get("title", "").strip()
    if not title:
        flash("Give your task a name first.", "error")
    elif len(title) > 160:
        flash("Keep task names under 160 characters.", "error")
    else:
        get_db().execute(
            "INSERT INTO todos (title, created_at) VALUES (?, ?)",
            (title, datetime.now().strftime("%b %d, %Y")),
        )
        get_db().commit()
        flash("Task added to your list.", "success")
    return redirect(url_for("index"))


@app.post("/todos/<int:todo_id>/toggle")
def toggle_todo(todo_id):
    db = get_db()
    todo = db.execute("SELECT completed FROM todos WHERE id = ?", (todo_id,)).fetchone()
    if todo is None:
        abort(404)
    db.execute("UPDATE todos SET completed = ? WHERE id = ?", (1 - todo["completed"], todo_id))
    db.commit()
    return redirect(url_for("index", view=request.form.get("view", "all")))


@app.post("/todos/<int:todo_id>/delete")
def delete_todo(todo_id):
    db = get_db()
    cursor = db.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    if cursor.rowcount == 0:
        abort(404)
    db.commit()
    return redirect(url_for("index", view=request.form.get("view", "all")))


@app.post("/todos/clear-completed")
def clear_completed():
    get_db().execute("DELETE FROM todos WHERE completed = 1")
    get_db().commit()
    flash("Completed tasks cleared.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
