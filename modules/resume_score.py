def calculate_resume_score(text, skills):

    text_lower = text.lower()

    score = 0

    # 1. Skills - 30 points
    if len(skills) >= 5:
        score += 30
    elif len(skills) >= 3:
        score += 20
    elif len(skills) >= 1:
        score += 10

    # 2. Education - 20 points
    education_keywords = [
        "education",
        "b.tech",
        "bachelor",
        "degree",
        "university",
        "college",
        "cgpa"
    ]

    if any(word in text_lower for word in education_keywords):
        score += 20

    # 3. Projects - 20 points
    project_keywords = [
        "project",
        "projects",
        "developed",
        "implemented"
    ]

    if any(word in text_lower for word in project_keywords):
        score += 20

    # 4. Certifications - 10 points
    certification_keywords = [
        "certification",
        "certifications",
        "certificate",
        "certificates",
        "course",
        "courses"
    ]

    if any(word in text_lower for word in certification_keywords):
        score += 10

    # 5. Experience - 10 points
    experience_keywords = [
        "experience",
        "internship",
        "intern",
        "worked",
        "employment"
    ]

    if any(word in text_lower for word in experience_keywords):
        score += 10

    # 6. Contact information - 10 points
    has_email = "@" in text
    has_phone = any(char.isdigit() for char in text)

    if has_email and has_phone:
        score += 10

    return score