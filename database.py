import sqlite3
from werkzeug.security import generate_password_hash

DATABASE = "employee.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'employee',
            department TEXT DEFAULT 'General'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            productivity REAL DEFAULT 0,
            attendance REAL DEFAULT 0,
            task_completion REAL DEFAULT 0,
            quality REAL DEFAULT 0,
            teamwork REAL DEFAULT 0,
            communication REAL DEFAULT 0,
            FOREIGN KEY(employee_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS goals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            goal TEXT NOT NULL,
            target REAL DEFAULT 100,
            progress REAL DEFAULT 0,
            status TEXT DEFAULT 'In Progress',
            FOREIGN KEY(employee_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL,
            feedback TEXT NOT NULL,
            rating REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(employee_id) REFERENCES users(id)
        )
    """)

    # Create default HR account
    cursor.execute(
        "SELECT id FROM users WHERE email = ?",
        ("admin@company.com",)
    )

    admin = cursor.fetchone()

    if admin is None:
        cursor.execute("""
            INSERT INTO users
            (name, email, password, role, department)
            VALUES (?, ?, ?, ?, ?)
        """, (
            "HR Administrator",
            "admin@company.com",
            generate_password_hash("admin123"),
            "hr",
            "Human Resources"
        ))

    # Create demo employees
    demo_employees = [
        (
            "John Smith",
            "john@company.com",
            "employee123",
            "IT",
            90, 95, 85, 88, 84, 82
        ),
        (
            "Sarah Williams",
            "sarah@company.com",
            "employee123",
            "Finance",
            94, 97, 92, 95, 90, 91
        ),
        (
            "David Brown",
            "david@company.com",
            "employee123",
            "IT",
            72, 85, 70, 75, 78, 74
        ),
        (
            "Emily Davis",
            "emily@company.com",
            "employee123",
            "Marketing",
            88, 91, 86, 90, 92, 89
        )
    ]

    for employee in demo_employees:

        name, email, password, department = employee[:4]

        cursor.execute(
            "SELECT id FROM users WHERE email = ?",
            (email,)
        )

        existing = cursor.fetchone()

        if existing is None:

            cursor.execute("""
                INSERT INTO users
                (name, email, password, role, department)
                VALUES (?, ?, ?, 'employee', ?)
            """, (
                name,
                email,
                generate_password_hash(password),
                department
            ))

            employee_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO performance
                (
                    employee_id,
                    productivity,
                    attendance,
                    task_completion,
                    quality,
                    teamwork,
                    communication
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                employee_id,
                employee[4],
                employee[5],
                employee[6],
                employee[7],
                employee[8],
                employee[9]
            ))

            cursor.execute("""
                INSERT INTO goals
                (employee_id, goal, target, progress, status)
                VALUES (?, ?, ?, ?, ?)
            """, (
                employee_id,
                "Improve task completion",
                100,
                employee[6],
                "In Progress"
            ))

    connection.commit()
    connection.close()