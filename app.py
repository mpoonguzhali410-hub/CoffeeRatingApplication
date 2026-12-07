
from flask import Flask, render_template, jsonify
import sqlite3

app = Flask(__name__)

# Connect to SQLite database
def get_db_connection():
    conn = sqlite3.connect("coffee.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create table and insert coffees
def create_table():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            votes INTEGER DEFAULT 0
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0]

    if count == 0:
        coffees = [
            ("Cappuccino", 0),
            ("Latte", 0),
            ("Espresso", 0),
            ("Mocha", 0),
            ("Americano", 0)
        ]

        conn.executemany(
            "INSERT INTO items (name, votes) VALUES (?, ?)",
            coffees
        )

    conn.commit()
    conn.close()

# Display homepage
@app.route("/")
def home():
    return render_template("index.html")

# Get all coffee items
@app.route("/items", methods=["GET"])
def get_items():
    conn = get_db_connection()

    items = conn.execute(
        "SELECT * FROM items ORDER BY votes DESC, id ASC"
    ).fetchall()

    conn.close()

    return jsonify([
        dict(item) for item in items
    ])

# Vote for a coffee
@app.route("/items/<int:item_id>/vote", methods=["POST"])
def vote(item_id):
    conn = get_db_connection()

    cursor = conn.execute(
        "UPDATE items SET votes = votes + 1 WHERE id = ?",
        (item_id,)
    )

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Coffee not found"}), 404

    conn.commit()

    item = conn.execute(
        "SELECT * FROM items WHERE id = ?",
        (item_id,)
    ).fetchone()

    conn.close()

    return jsonify(dict(item))

if __name__ == "__main__":
    create_table()
    app.run(debug=True)
