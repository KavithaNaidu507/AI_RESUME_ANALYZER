import pandas as pd


def extract_skills(resume_text):

    skills = []

    skill_data = pd.read_csv("datasets/skills.csv")

    for skill in skill_data["skill"]:

        if skill.lower() in resume_text.lower():
            skills.append(skill)

    return skills