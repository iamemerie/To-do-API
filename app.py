from flask import Flask, jsonify

from auth import auth_bp
from db import init_db
from routes import tasks_bp

app = Flask(__name__)
app.register_blueprint(auth_bp)
app.register_blueprint(tasks_bp)


@app.get("/")
def home():
    return jsonify(message="To-do API is running")


if __name__ == "__main__":
    init_db()
    app.run(debug=True) 