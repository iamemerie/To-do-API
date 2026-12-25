from flask import Blueprint, g, jsonify, request

from auth import login_required
from db import get_db

tasks_bp = Blueprint("tasks", __name__)


def check_owner(task_id):
    """Return (row, None) if the task is yours, else (None, error_response)."""
    conn = get_db()
    row = conn.execute(
        "SELECT ID, Title, Done, CreatedAt, UserID FROM Tasks WHERE ID = ?",
        (task_id,),
    ).fetchone()
    conn.close()

    if row is None:
        return None, (jsonify(error="Task not found"), 404)
    if row["UserID"] != g.user_id:
        return None, (jsonify(error="Forbidden"), 403)
    return row, None


@tasks_bp.get("/tasks")
@login_required
def list_tasks():
    search = request.args.get("search", "").strip()
    done = request.args.get("done")

    conditions = ["UserID = ?"]
    params = [g.user_id]

    if search:
        conditions.append("Title LIKE ?")
        params.append(f"%{search}%")

    if done is not None:
        if done not in ("0", "1"):
            return jsonify(error="'done' must be 0 or 1"), 400
        conditions.append("Done = ?")
        params.append(int(done))

    sql = ("SELECT ID, Title, Done, CreatedAt FROM Tasks WHERE "
           + " AND ".join(conditions))

    conn = get_db()
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@tasks_bp.get("/tasks/<int:task_id>")
@login_required
def get_task(task_id):
    row, error = check_owner(task_id)
    if error:
        return error
    return jsonify(id=row["ID"], title=row["Title"],
                   done=row["Done"], created_at=row["CreatedAt"])


@tasks_bp.post("/tasks")
@login_required
def add_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()

    if not title:
        return jsonify(error="Title is required"), 400

    conn = get_db()
    cur = conn.execute(
        "INSERT INTO Tasks (Title, UserID) VALUES (?, ?)", (title, g.user_id)
    )
    conn.commit()
    new_id = cur.lastrowid
    conn.close()

    return jsonify(id=new_id, title=title, done=0), 201


@tasks_bp.put("/tasks/<int:task_id>")
@login_required
def update_task(task_id):
    row, error = check_owner(task_id)
    if error:
        return error

    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    done = data.get("done")

    if not title and done is None:
        return jsonify(error="At least one of 'title' or 'done' is required"), 400
    if done is not None and done not in (0, 1):
        return jsonify(error="'done' must be 0 or 1"), 400

    conn = get_db()
    conn.execute(
        "UPDATE Tasks SET Title = COALESCE(?, Title), Done = COALESCE(?, Done) "
        "WHERE ID = ? AND UserID = ?",
        (title or None, done, task_id, g.user_id),
    )
    conn.commit()
    conn.close()
    return jsonify(message="Task updated")


@tasks_bp.delete("/tasks/<int:task_id>")
@login_required
def delete_task(task_id):
    row, error = check_owner(task_id)
    if error:
        return error

    conn = get_db()
    conn.execute("DELETE FROM Tasks WHERE ID = ? AND UserID = ?", (task_id, g.user_id))
    conn.commit()
    conn.close()
    return "", 204