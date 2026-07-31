def calculate_final_match(skill_match, ai_match):

    final_score = (
        (skill_match * 0.40) +
        (ai_match * 0.60)
    )

    return round(final_score, 2)