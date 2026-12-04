from flask import Flask, jsonify, render_template, request
import sqlite3

app = Flask(__name__)
DATABASE = "notes.db"


def init_db():
    with sqlite3.connect(DATABASE) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/notes", methods=["GET"])
def get_notes():
    with sqlite3.connect(DATABASE) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT id, content, created_at FROM notes ORDER BY id DESC"
        ).fetchall()
        return jsonify([dict(row) for row in rows])


@app.route("/api/notes", methods=["POST"])
def add_note():
    data = request.get_json(silent=True) or {}
    content = data.get("content", "").strip()

    if not content:
        return jsonify({"error": "Note cannot be empty"}), 400

    with sqlite3.connect(DATABASE) as connection:
        cursor = connection.execute(
            "INSERT INTO notes (content) VALUES (?)", (content,)
        )
        note_id = cursor.lastrowid

    return jsonify({"id": note_id, "content": content}), 201


if __name__ == "__main__":
    init_db()
    app.run(debug=True)