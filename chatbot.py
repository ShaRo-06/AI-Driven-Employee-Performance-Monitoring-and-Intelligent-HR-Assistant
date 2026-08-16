import os
import requests
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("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")

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

# You can change this model later.
MODEL = "openrouter/free"


def generate_ai_response(question, employee_data):

    if not OPENROUTER_API_KEY:
        return generate_fallback_response(
            question,
            employee_data
        )

    prompt = f"""
You are an AI Employee Performance Assistant.

Your job is to analyze employee performance data
and provide useful, professional and understandable
answers.

Employee Information:
Name: {employee_data['name']}
Department: {employee_data['department']}

Performance Metrics:
Overall Performance: {employee_data['score']}%
Performance Category: {employee_data['category']}

Productivity: {employee_data['productivity']}%
Attendance: {employee_data['attendance']}%
Task Completion: {employee_data['task_completion']}%
Quality of Work: {employee_data['quality']}%
Teamwork: {employee_data['teamwork']}%
Communication: {employee_data['communication']}%

Employee Question:
{question}

Instructions:

1. Answer the employee's question directly.
2. Use only the employee data provided above.
3. Do not invent statistics.
4. Explain performance clearly.
5. Mention strengths when relevant.
6. Mention improvement areas when relevant.
7. Give practical recommendations.
8. Keep the response professional and concise.
"""

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "http://127.0.0.1:5000",
        "X-Title": "Employee Performance AI"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are an employee performance "
                    "analysis assistant."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.4,
        "max_tokens": 500
    }

    try:

        response = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=30
        )

        if response.status_code != 200:

            print(
                "OpenRouter Error:",
                response.status_code,
                response.text
            )

            return generate_fallback_response(
                question,
                employee_data
            )

        result = response.json()

        return (
            result["choices"][0]
            ["message"]
            ["content"]
        )

    except Exception as error:

        print(
            "OpenRouter connection error:",
            error
        )

        return generate_fallback_response(
            question,
            employee_data
        )


def generate_fallback_response(question, data):

    question = question.lower()

    if "performance" in question or "score" in question:

        return (
            f"{data['name']}'s current performance "
            f"score is {data['score']}%, which is "
            f"classified as {data['category']}."
        )

    if "improve" in question:

        areas = []

        metrics = {
            "productivity": data["productivity"],
            "attendance": data["attendance"],
            "task completion": data["task_completion"],
            "quality": data["quality"],
            "teamwork": data["teamwork"],
            "communication": data["communication"]
        }

        for name, value in metrics.items():

            if value < 75:
                areas.append(name)

        if areas:

            return (
                "Your main improvement areas are: "
                + ", ".join(areas)
                + ". Focus on these areas to improve "
                "your overall performance."
            )

        return (
            "Your performance is strong. Continue "
            "maintaining consistency and developing "
            "your professional skills."
        )

    if "productivity" in question:

        return (
            f"Your productivity score is "
            f"{data['productivity']}%."
        )

    if "attendance" in question:

        return (
            f"Your attendance score is "
            f"{data['attendance']}%."
        )

    if "task" in question:

        return (
            f"Your task completion score is "
            f"{data['task_completion']}%."
        )

    if "strength" in question:

        metrics = {
            "Productivity": data["productivity"],
            "Attendance": data["attendance"],
            "Task Completion": data["task_completion"],
            "Quality": data["quality"],
            "Teamwork": data["teamwork"],
            "Communication": data["communication"]
        }

        strongest = max(
            metrics,
            key=metrics.get
        )

        return (
            f"Your strongest area is {strongest}, "
            f"with a score of {metrics[strongest]}%."
        )

    return (
        "I can help you understand your performance, "
        "identify strengths, find improvement areas, "
        "and provide recommendations. Try asking "
        "'What is my performance?' or "
        "'How can I improve?'"
    )