import datetime
import hashlib
import hmac
import os
import sqlite3
from functools import wraps

import jwt
from flask import Blueprint, g, jsonify, request

from db import get_db

auth_bp = Blueprint("auth", __name__)

JWT_SECRET = os.environ.get("JWT_SECRET", "dev-only-change-me")


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify(error="Login required"), 401
        token = header[len("Bearer "):]
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        except jwt.PyJWTError:
            return jsonify(error="Invalid or expired token"), 401
        g.user_id = int(payload["sub"])
        return view(*args, **kwargs)
    return wrapper


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or len(password) < 8:
        return jsonify(error="Email and a password of 8+ characters required"), 400

    salt = os.urandom(16)
    pw_hash = hash_password(password, salt)

    conn = get_db()
    try:
        cur = conn.execute(
            "INSERT INTO Users (Email, PwHash, Salt) VALUES (?, ?, ?)",
            (email, pw_hash, salt),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify(error="Email already registered"), 409
    user_id = cur.lastrowid
    conn.close()

    return jsonify(id=user_id, email=email), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    conn = get_db()
    row = conn.execute(
        "SELECT ID, PwHash, Salt FROM Users WHERE Email = ?", (email,)
    ).fetchone()
    conn.close()

    if row is None or not hmac.compare_digest(
        row["PwHash"], hash_password(password, row["Salt"])
    ):
        return jsonify(error="Invalid email or password"), 401

    now = datetime.datetime.now(datetime.timezone.utc)
    token = jwt.encode(
        {"sub": str(row["ID"]), "iat": now, "exp": now + datetime.timedelta(hours=1)},
        JWT_SECRET,
        algorithm="HS256",
    )
    return jsonify(token=token, token_type="Bearer", expires_in=3600), 200


@auth_bp.get("/me")
@login_required
def me():
    return jsonify(user_id=g.user_id)