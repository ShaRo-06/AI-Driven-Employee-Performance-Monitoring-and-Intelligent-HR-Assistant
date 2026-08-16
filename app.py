# app.py

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    jsonify
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from database import get_connection, init_database

from performance import (
    calculate_score,
    get_category,
    generate_recommendations
)

from chatbot import generate_ai_response


# -------------------------------------------------
# FLASK APPLICATION
# -------------------------------------------------

app = Flask(__name__)

app.secret_key = "employee-performance-secret-key"


# -------------------------------------------------
# INITIALIZE DATABASE
# -------------------------------------------------

init_database()


# -------------------------------------------------
# HOME
# -------------------------------------------------

@app.route("/")
def home():

    if "user_id" in session:

        if session["role"] == "hr":
            return redirect(url_for("hr_dashboard"))

        return redirect(url_for("employee_dashboard"))

    return redirect(url_for("login"))


# -------------------------------------------------
# LOGIN
# -------------------------------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip()
        password = request.form["password"]

        connection = get_connection()

        user = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        connection.close()

        if user and check_password_hash(
            user["password"],
            password
        ):

            session["user_id"] = user["id"]
            session["name"] = user["name"]
            session["role"] = user["role"]

            if user["role"] == "hr":
                return redirect(
                    url_for("hr_dashboard")
                )

            return redirect(
                url_for("employee_dashboard")
            )

        return render_template(
            "login.html",
            error="Invalid email or password"
        )

    return render_template("login.html")


# -------------------------------------------------
# REGISTER
# -------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        password = request.form["password"]
        department = request.form["department"].strip()

        if not name or not email or not password or not department:

            return render_template(
                "register.html",
                error="Please fill all fields."
            )

        connection = get_connection()

        try:

            cursor = connection.cursor()

            cursor.execute(
                """
                INSERT INTO users
                (
                    name,
                    email,
                    password,
                    role,
                    department
                )
                VALUES (?, ?, ?, 'employee', ?)
                """,
                (
                    name,
                    email,
                    generate_password_hash(password),
                    department
                )
            )

            employee_id = cursor.lastrowid

            cursor.execute(
                """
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
                VALUES (?, 0, 0, 0, 0, 0, 0)
                """,
                (employee_id,)
            )

            connection.commit()

        except Exception as error:

            connection.rollback()

            print("Registration error:", error)

            connection.close()

            return render_template(
                "register.html",
                error="Email already exists."
            )

        connection.close()

        return redirect(
            url_for("login")
        )

    return render_template("register.html")


# -------------------------------------------------
# EMPLOYEE DASHBOARD
# -------------------------------------------------

@app.route("/employee")
def employee_dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] != "employee":
        return redirect(url_for("hr_dashboard"))

    connection = get_connection()

    user = connection.execute(
        """
        SELECT *
        FROM users
        WHERE id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    performance = connection.execute(
        """
        SELECT *
        FROM performance
        WHERE employee_id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    goals = connection.execute(
        """
        SELECT *
        FROM goals
        WHERE employee_id = ?
        """,
        (session["user_id"],)
    ).fetchall()

    connection.close()

    if performance is None:

        return render_template(
            "employee_dashboard.html",
            user=user,
            performance=None,
            score=0,
            category="No Data",
            recommendations=[
                "Performance data is not available yet."
            ],
            goals=goals
        )

    score = calculate_score(performance)

    category = get_category(score)

    recommendations = generate_recommendations(
        performance
    )

    return render_template(
        "employee_dashboard.html",
        user=user,
        performance=performance,
        score=score,
        category=category,
        recommendations=recommendations,
        goals=goals
    )


# -------------------------------------------------
# HR DASHBOARD
# -------------------------------------------------

@app.route("/hr")
def hr_dashboard():

    if "user_id" not in session:
        return redirect(url_for("login"))

    if session["role"] != "hr":
        return redirect(
            url_for("employee_dashboard")
        )

    connection = get_connection()

    employees = connection.execute(
        """
        SELECT
            users.id,
            users.name,
            users.email,
            users.department,
            performance.productivity,
            performance.attendance,
            performance.task_completion,
            performance.quality,
            performance.teamwork,
            performance.communication

        FROM users

        JOIN performance
        ON users.id = performance.employee_id

        WHERE users.role = 'employee'
        """
    ).fetchall()

    connection.close()

    employee_data = []

    for employee in employees:

        score = calculate_score(employee)

        category = get_category(score)

        employee_data.append({
            "id": employee["id"],
            "name": employee["name"],
            "email": employee["email"],
            "department": employee["department"],
            "score": score,
            "category": category
        })

    total_employees = len(employee_data)

    if total_employees > 0:

        average_score = round(
            sum(
                employee["score"]
                for employee in employee_data
            ) / total_employees,
            2
        )

    else:

        average_score = 0

    top_performers = len([
        employee
        for employee in employee_data
        if employee["score"] >= 90
    ])

    needs_improvement = len([
        employee
        for employee in employee_data
        if employee["score"] < 60
    ])

    return render_template(
        "hr_dashboard.html",
        employees=employee_data,
        total_employees=total_employees,
        average_score=average_score,
        top_performers=top_performers,
        needs_improvement=needs_improvement
    )


# -------------------------------------------------
# CHATBOT PAGE
# -------------------------------------------------

@app.route("/chatbot")
def chatbot_page():

    if "user_id" not in session:
        return redirect(url_for("login"))

    return render_template(
        "chatbot.html",
        name=session["name"]
    )


# -------------------------------------------------
# CHATBOT API
# -------------------------------------------------

@app.route("/api/chat", methods=["POST"])
def chat():

    if "user_id" not in session:

        return jsonify({
            "error": "Unauthorized"
        }), 401

    data = request.get_json()

    if not data:

        return jsonify({
            "response": "Invalid request."
        }), 400

    question = data.get(
        "message",
        ""
    ).strip()

    if not question:

        return jsonify({
            "response": "Please enter a question."
        })

    connection = get_connection()

    user = connection.execute(
        """
        SELECT *
        FROM users
        WHERE id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    performance = connection.execute(
        """
        SELECT *
        FROM performance
        WHERE employee_id = ?
        """,
        (session["user_id"],)
    ).fetchone()

    connection.close()

    if not user or not performance:

        return jsonify({
            "response": "Employee performance data was not found."
        })

    score = calculate_score(performance)

    category = get_category(score)

    employee_data = {

        "name": user["name"],

        "department": user["department"],

        "score": score,

        "category": category,

        "productivity": performance["productivity"],

        "attendance": performance["attendance"],

        "task_completion": performance["task_completion"],

        "quality": performance["quality"],

        "teamwork": performance["teamwork"],

        "communication": performance["communication"]
    }

    response = generate_ai_response(
        question,
        employee_data
    )

    return jsonify({
        "response": response
    })


# -------------------------------------------------
# LOGOUT
# -------------------------------------------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(
        url_for("login")
    )


# -------------------------------------------------
# START SERVER
# -------------------------------------------------

if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )