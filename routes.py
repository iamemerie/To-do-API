from flask import Blueprint, jsonify, request
from db import get_db

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.get("/tasks")
def list_tasks():
    conn = get_db()
    rows = conn.execute(
        "SELECT ID, Title, Done, CreatedAt FROM Tasks"
    ).fetchall()
    conn.close()
    return jsonify([dict(row) for row in rows])


@tasks_bp.post("/tasks")
def add_task():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()

    if not title:
        return jsonify(error="Title is required"), 400

    conn = get_db()
    cur = conn.execute("INSERT INTO Tasks (Title) VALUES (?)", (title,))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()

    return jsonify(id=new_id, title=title, done=0), 201


@tasks_bp.get("/tasks/<int:task_id>")
def get_task(task_id):
    conn = get_db()
    row = conn.execute(
        "SELECT ID, Title, Done, CreatedAt FROM Tasks WHERE ID = ?", (task_id,)
    ).fetchone()
    conn.close()

    if row is None:
        return jsonify(error="Task not found"), 404

    return jsonify(dict(row))

@tasks_bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    conn = get_db()
    cur = conn.execute("DELETE FROM Tasks WHERE ID = ?", (task_id,))
    conn.commit()
    deleted = cur.rowcount
    conn.close()

    if deleted == 0:
        return jsonify(error="Task not found"), 404

    return "", 204

@tasks_bp.put("/tasks/<int:task_id>")
def update_task(task_id):
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    done = data.get("done")

    if not title and done is None:
        return jsonify(error="At least one of 'title' or 'done' is required"), 400

    conn = get_db()
    cur = conn.execute(
        "UPDATE Tasks SET Title = COALESCE(?, Title), Done = COALESCE(?, Done) WHERE ID = ?",
        (title if title else None, done if done is not None else None, task_id),
    )
    conn.commit()
    updated = cur.rowcount
    conn.close()

    if updated == 0:
        return jsonify(error="Task not found"), 404

    return "", 204

 