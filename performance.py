# performance.py


# -------------------------------------------------
# PERFORMANCE WEIGHTS
# -------------------------------------------------

WEIGHTS = {
    "productivity": 0.20,
    "attendance": 0.15,
    "task_completion": 0.20,
    "quality": 0.20,
    "teamwork": 0.10,
    "communication": 0.15
}


# -------------------------------------------------
# CALCULATE PERFORMANCE SCORE
# -------------------------------------------------

def calculate_score(performance):

    score = (
        performance["productivity"] * WEIGHTS["productivity"]
        + performance["attendance"] * WEIGHTS["attendance"]
        + performance["task_completion"] * WEIGHTS["task_completion"]
        + performance["quality"] * WEIGHTS["quality"]
        + performance["teamwork"] * WEIGHTS["teamwork"]
        + performance["communication"] * WEIGHTS["communication"]
    )

    return round(score, 2)


# -------------------------------------------------
# GET PERFORMANCE CATEGORY
# -------------------------------------------------

def get_category(score):

    if score >= 90:
        return "Excellent"

    elif score >= 75:
        return "Good"

    elif score >= 60:
        return "Average"

    else:
        return "Needs Improvement"


# -------------------------------------------------
# GENERATE RECOMMENDATIONS
# -------------------------------------------------

def generate_recommendations(performance):

    recommendations = []

    if performance["productivity"] < 75:

        recommendations.append(
            "Improve productivity by planning daily tasks "
            "and prioritizing important work."
        )

    if performance["attendance"] < 75:

        recommendations.append(
            "Improve attendance and maintain consistent "
            "participation at work."
        )

    if performance["task_completion"] < 75:

        recommendations.append(
            "Focus on completing assigned tasks on time "
            "and tracking unfinished tasks."
        )

    if performance["quality"] < 75:

        recommendations.append(
            "Focus on improving the quality and accuracy "
            "of your work."
        )

    if performance["teamwork"] < 75:

        recommendations.append(
            "Improve collaboration and communication "
            "with your team members."
        )

    if performance["communication"] < 75:

        recommendations.append(
            "Work on professional communication and "
            "provide clearer work updates."
        )

    if not recommendations:

        recommendations.append(
            "Your performance is strong. Continue maintaining "
            "consistency and developing your professional skills."
        )

    return recommendations


# -------------------------------------------------
# COMPLETE PERFORMANCE ANALYSIS
# -------------------------------------------------

def analyze_performance(performance):

    score = calculate_score(performance)

    category = get_category(score)

    recommendations = generate_recommendations(
        performance
    )

    return {
        "score": score,
        "category": category,
        "recommendations": recommendations
    }