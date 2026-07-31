def generate_recommendations(missing_skills):

    recommendations = []

    skill_advice = {

        "python": "Improve Python programming and practice data analysis libraries like Pandas and NumPy.",

        "sql": "Practice advanced SQL queries, joins, and database optimization.",

        "machine learning": "Learn ML algorithms and build prediction projects.",

        "deep learning": "Study neural networks and frameworks like TensorFlow.",

        "power bi": "Learn dashboard creation and business data visualization.",

        "tableau": "Practice creating interactive data visualizations.",

        "statistics": "Strengthen probability and statistical analysis concepts.",

        "aws": "Learn cloud fundamentals and AWS services.",

        "docker": "Learn containerization and deployment workflows."
    }


    for skill in missing_skills:

        if skill.lower() in skill_advice:

            recommendations.append(
                skill_advice[skill.lower()]
            )

        else:

            recommendations.append(
                "Learn " + skill + " to improve your job readiness."
            )


    return recommendations