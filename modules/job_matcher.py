import pandas as pd


def match_job_description(resume_skills, job_description):

    skill_data = pd.read_csv("datasets/skills.csv")

    all_skills = skill_data["skill"].tolist()

    job_description = job_description.lower()

    required_skills = []

    for skill in all_skills:
        if skill.lower() in job_description:
            required_skills.append(skill)


    matched_skills = []
    missing_skills = []


    for skill in required_skills:

        if skill.lower() in [x.lower() for x in resume_skills]:
            matched_skills.append(skill)

        else:
            missing_skills.append(skill)


    if len(required_skills) > 0:
        match_percentage = int(
            (len(matched_skills) / len(required_skills)) * 100
        )
    else:
        match_percentage = 0


    return match_percentage, matched_skills, missing_skills