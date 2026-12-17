from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db, init_db
from functools import wraps

app = Flask(__name__)
app.secret_key = "online_exam_secret_key_2026"

init_db()


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "student_id" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    return wrapper


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        if not name or len(password) < 8:
            flash("Enter a name and password of at least 8 characters.")
            return redirect(url_for("register"))

        conn = get_db()

        try:
            conn.execute(
                "INSERT INTO students (name,email,password) VALUES (?,?,?)",
                (name, email, generate_password_hash(password))
            )
            conn.commit()
            flash("Registration successful! Please login.")
            return redirect(url_for("login"))

        except Exception:
            flash("This email may already be registered.")

        finally:
            conn.close()

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db()
        student = conn.execute(
            "SELECT * FROM students WHERE email=?",
            (email,)
        ).fetchone()
        conn.close()

        if student and check_password_hash(student["password"], password):
            session["student_id"] = student["id"]
            session["student_name"] = student["name"]
            return redirect(url_for("dashboard"))

        flash("Invalid email or password.")

    return render_template("login.html")


@app.route("/dashboard")
@login_required
def dashboard():
    conn = get_db()

    exams = conn.execute(
        "SELECT * FROM exams"
    ).fetchall()

    results = conn.execute("""
        SELECT results.*, exams.title
        FROM results
        JOIN exams ON results.exam_id = exams.id
        WHERE results.student_id = ?
        ORDER BY results.id DESC
    """, (session["student_id"],)).fetchall()

    conn.close()

    return render_template(
        "dashboard.html",
        exams=exams,
        results=results
    )


@app.route("/exam/<int:exam_id>")
@login_required
def exam(exam_id):
    conn = get_db()

    exam_data = conn.execute(
        "SELECT * FROM exams WHERE id=?",
        (exam_id,)
    ).fetchone()

    questions = conn.execute("""
        SELECT id, question, option_a, option_b,
        option_c, option_d
        FROM questions WHERE exam_id=?
    """, (exam_id,)).fetchall()

    conn.close()

    if not exam_data or not questions:
        flash("Examination not found.")
        return redirect(url_for("dashboard"))

    return render_template(
        "exam.html",
        exam=exam_data,
        questions=questions
    )


@app.route("/submit/<int:exam_id>", methods=["POST"])
@login_required
def submit_exam(exam_id):
    conn = get_db()

    questions = conn.execute(
        "SELECT id, answer FROM questions WHERE exam_id=?",
        (exam_id,)
    ).fetchall()

    if not questions:
        conn.close()
        flash("No questions found.")
        return redirect(url_for("dashboard"))

    score = 0

    for q in questions:
        selected = request.form.get(str(q["id"]), "")
        if selected == q["answer"]:
            score += 1

    conn.execute("""
        INSERT INTO results
        (student_id, exam_id, score, total)
        VALUES (?, ?, ?, ?)
    """, (
        session["student_id"],
        exam_id,
        score,
        len(questions)
    ))

    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        score=score,
        total=len(questions)
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)