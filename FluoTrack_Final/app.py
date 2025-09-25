from flask import Flask, request, jsonify, send_from_directory
from db import get_connection

app = Flask(__name__, static_folder="static")

# ------------------ USER AUTH ------------------

@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.json
    name, email, password = data["name"], data["email"], data["password"]

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
    if cursor.fetchone():
        return jsonify({"error": "Email already exists"}), 400

    cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)", 
                   (name, email, password))
    conn.commit()

    return jsonify({"message": "User registered successfully"}), 201


@app.route("/api/login", methods=["POST"])
def login():
    data = request.json
    email, password = data["email"], data["password"]

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
    user = cursor.fetchone()

    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    return jsonify({"id": user["id"], "name": user["name"], "email": user["email"]})


# ------------------ SAMPLES ------------------

@app.route("/api/samples", methods=["POST"])
def save_sample():
    data = request.json
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""INSERT INTO samples (user_id, sample_id, location, operator, particle_count) 
                      VALUES (%s, %s, %s, %s, %s)""",
                   (data["user_id"], data["sample_id"], data["location"], data["operator"], data["particle_count"]))
    conn.commit()

    return jsonify({"message": "Sample saved"}), 201


@app.route("/api/samples/<int:user_id>", methods=["GET"])
def get_samples(user_id):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM samples WHERE user_id=%s ORDER BY timestamp DESC", (user_id,))
    samples = cursor.fetchall()

    return jsonify(samples)


@app.route("/api/samples/delete/<int:sample_id>", methods=["DELETE"])
def delete_sample(sample_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM samples WHERE id=%s", (sample_id,))
    conn.commit()
    return jsonify({"message": "Sample deleted"})


# ------------------ FRONTEND ------------------
@app.route("/")
def index():
    return send_from_directory("static", "index.html")


if __name__ == "__main__":
    app.run(debug=True)
