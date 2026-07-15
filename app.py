import os
from datetime import datetime, timedelta, timezone

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import mysql.connector

# Create the Flask app and enable cross-origin requests
app = Flask(__name__, static_folder="static")
CORS(app)


def get_db_connection(database_name=None):
    # Connect to the MySQL database using environment settings
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "Vivek@12"),
        database=database_name or os.getenv("DB_NAME", "student_management"),
        autocommit=False,
    )


def get_active_connection():
    # Reuse the database connection if it is still active
    global db
    if db is None or not db.is_connected():
        try:
            if db is not None:
                db.close()
        except Exception:
            pass
        db = get_db_connection()
        db.ping(reconnect=True, attempts=3, delay=1)
    return db

# Return the current time in Indian Standard Time
def get_ist_timestamp():
    return datetime.now(timezone.utc) + timedelta(hours=5, minutes=30)


def format_student_time(value):
    if isinstance(value, datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S IST")
    return value


def serialize_students(students):
    for student in students:
        if "enrolled_on" in student:
            student["enrolled_on"] = format_student_time(student["enrolled_on"])
    return students


def init_db_schema():
    # Create the database and students table if they do not exist
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "Vivek@12"),
        autocommit=False,
    )
    try:
        cursor = conn.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS student_management")
        cursor.execute("USE student_management")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                email VARCHAR(100) NOT NULL UNIQUE,
                phone VARCHAR(15) NOT NULL,
                course VARCHAR(50) NOT NULL,
                enrolled_on DATETIME NOT NULL
            )
        """)
        cursor.execute("ALTER TABLE students MODIFY enrolled_on DATETIME NOT NULL")
        conn.commit()
    finally:
        conn.close()


try:
    init_db_schema()
    db = get_db_connection()
    db.ping(reconnect=True, attempts=3, delay=1)
except mysql.connector.Error as exc:
    db = None
    app.logger.error("MySQL connection failed: %s", exc)


def get_student_data():
    # Read form data from the incoming JSON request
    data = request.get_json(silent=True) or {}
    return (
        data.get("full_name", "").strip(),
        data.get("email", "").strip(),
        data.get("phone", "").strip(),
        data.get("course", "").strip(),
    )

# Allow only 10-digit phone numbers
def is_valid_phone(phone):
    return phone.isdigit() and len(phone) == 10

# Home Page Route
@app.route("/")
def home():
    return send_from_directory("static", "index.html")

# To Fetch All students data
@app.route("/api/students", methods=["GET"])
def get_students():
    conn = get_active_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM students ORDER BY id DESC")
        students = cursor.fetchall()
        return jsonify({"success": True, "count": len(students), "students": serialize_students(students)})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()

# To Add a new Student
@app.route("/api/students", methods=["POST"])
def add_student():
    full_name, email, phone, course = get_student_data()

    if not all([full_name, email, phone, course]):
        return jsonify({"success": False, "message": "All fields are required."}), 400

    if not is_valid_phone(phone):
        return jsonify({"success": False, "message": "Phone number must be exactly 10 digits."}), 400

    conn = get_active_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        enrolled_at = get_ist_timestamp()
        cursor.execute(
            "INSERT INTO students (full_name, email, phone, course, enrolled_on) VALUES (%s, %s, %s, %s, %s)",
            (full_name, email, phone, course, enrolled_at),
        )
        conn.commit()
        return jsonify({"success": True, "message": "Student added successfully."}), 201
    except mysql.connector.IntegrityError:
        return jsonify({"success": False, "message": "Email already exists."}), 400
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

# To Update an existing student data by id
@app.route("/api/students/<int:id>", methods=["PUT"])
def update_student(id):
    full_name, email, phone, course = get_student_data()

    if not all([full_name, email, phone, course]):
        return jsonify({"success": False, "message": "All fields are required."}), 400

    if not is_valid_phone(phone):
        return jsonify({"success": False, "message": "Phone number must be exactly 10 digits."}), 400

    conn = get_active_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
        student = cursor.fetchone()

        if not student:
            return jsonify({"success": False, "message": "Student not found."}), 404

        cursor.execute(
            "UPDATE students SET full_name=%s, email=%s, phone=%s, course=%s WHERE id=%s",
            (full_name, email, phone, course, id),
        )
        conn.commit()
        return jsonify({"success": True, "message": "Student updated successfully."})
    except mysql.connector.IntegrityError:
        return jsonify({"success": False, "message": "Email already exists."}), 400
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()

# To Delete a student by id
@app.route("/api/students/<int:id>", methods=["DELETE"])
def delete_student(id):
    conn = get_active_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
        student = cursor.fetchone()

        if not student:
            return jsonify({"success": False, "message": "Student not found."}), 404

        cursor.execute("DELETE FROM students WHERE id=%s", (id,))
        conn.commit()
        return jsonify({"success": True, "message": "Student deleted successfully."})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        cursor.close()

# To Search students by name or course
@app.route("/api/students/search", methods=["GET"])
def search_student():
    keyword = request.args.get("q", "").strip()
    conn = get_active_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        value = "%" + keyword + "%"
        cursor.execute(
            "SELECT * FROM students WHERE full_name LIKE %s OR course LIKE %s ORDER BY id DESC",
            (value, value),
        )
        students = cursor.fetchall()
        return jsonify({"success": True, "count": len(students), "students": serialize_students(students)})
    finally:
        cursor.close()

# To Return counts for the dashboard cards
@app.route("/api/stats", methods=["GET"])
def dashboard_stats():
    conn = get_active_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT COUNT(*) AS total FROM students")
        total = cursor.fetchone()["total"]

        cursor.execute("SELECT course, COUNT(*) AS count FROM students GROUP BY course")
        course_stats = cursor.fetchall()

        return jsonify({"success": True, "total_students": total, "course_stats": course_stats})
    finally:
        cursor.close()


if __name__ == "__main__":
    app.run(debug=True)