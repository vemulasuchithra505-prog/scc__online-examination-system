import sqlite3
import os

def get_db():
    os.makedirs("instance", exist_ok=True)

    conn = sqlite3.connect("instance/exam.db")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS exams (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        duration INTEGER NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        exam_id INTEGER,
        question TEXT NOT NULL,
        option_a TEXT NOT NULL,
        option_b TEXT NOT NULL,
        option_c TEXT NOT NULL,
        option_d TEXT NOT NULL,
        answer TEXT NOT NULL
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id INTEGER,
        exam_id INTEGER,
        score INTEGER,
        total INTEGER
    )
    """)

    cursor.execute("""
    INSERT INTO exams (title, duration)
    SELECT 'Python Basics', 30
    WHERE NOT EXISTS (
        SELECT 1 FROM exams WHERE title='Python Basics'
    )
    """)

    exam_id = cursor.execute(
        "SELECT id FROM exams WHERE title='Python Basics'"
    ).fetchone()["id"]

    count = cursor.execute(
        "SELECT COUNT(*) FROM questions WHERE exam_id=?",
        (exam_id,)
    ).fetchone()[0]

    if count == 0:
        questions = [
            (exam_id, "Which language is Python?",
             "Programming language", "Operating system",
             "Database", "Browser", "A"),

            (exam_id, "Which symbol is used for comments?",
             "//", "#", "/*", "--", "B"),

            (exam_id, "Which function displays output?",
             "input()", "read()", "print()", "display()", "C"),

            (exam_id, "Which data type stores True or False?",
             "int", "str", "float", "bool", "D"),

            (exam_id, "Which keyword defines a function?",
             "def", "function", "fun", "define", "A")
        ]

        cursor.executemany("""
        INSERT INTO questions
        (exam_id, question, option_a, option_b,
         option_c, option_d, answer)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, questions)

    conn.commit()
    conn.close()