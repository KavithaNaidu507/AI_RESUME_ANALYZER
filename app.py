from flask import Flask, render_template, request
import os
from werkzeug.utils import secure_filename

from database import get_connection

from modules.resume_parser import extract_text_from_pdf, clean_text
from modules.skill_extractor import extract_skills
from modules.resume_score import calculate_resume_score
from modules.job_matcher import match_job_description
from modules.information_extractor import (
    extract_name,
    extract_email,
    extract_phone
)
from modules.recommendation import generate_recommendations
from modules.ai_matcher import calculate_semantic_match
from modules.final_match import calculate_final_match


app = Flask(__name__)


# =========================================================
# UPLOAD CONFIGURATION
# =========================================================

UPLOAD_FOLDER = "static/uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    return render_template("index.html")


# =========================================================
# DASHBOARD
# =========================================================

@app.route("/dashboard")
def dashboard():

    search = request.args.get("search", "").strip()
    match_filter = request.args.get("match_filter", "all")

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    # -----------------------------------------------------
    # Dashboard Statistics
    # -----------------------------------------------------

    cursor.execute("""
        SELECT
            COUNT(*) AS total_resumes,

            COALESCE(AVG(resume_score), 0)
                AS average_score,

            COALESCE(AVG(skill_match), 0)
                AS average_skill_match,

            COALESCE(AVG(ai_match), 0)
                AS average_ai_match,

            COALESCE(AVG(final_match), 0)
                AS average_match,

            COALESCE(MAX(final_match), 0)
                AS highest_match

        FROM resume_analysis
    """)

    statistics = cursor.fetchone()

    # -----------------------------------------------------
    # Resume Records
    # -----------------------------------------------------

    query = """
        SELECT *
        FROM resume_analysis
        WHERE 1=1
    """

    values = []

    # -----------------------------------------------------
    # Search
    # -----------------------------------------------------

    if search:

        query += """
            AND (
                candidate_name LIKE %s
                OR email LIKE %s
            )
        """

        search_value = "%" + search + "%"

        values.append(search_value)
        values.append(search_value)

    # -----------------------------------------------------
    # Match Filter
    # -----------------------------------------------------

    if match_filter == "80":

        query += """
            AND final_match >= %s
        """

        values.append(80)

    elif match_filter == "60":

        query += """
            AND final_match >= %s
        """

        values.append(60)

    elif match_filter == "40":

        query += """
            AND final_match >= %s
        """

        values.append(40)

    elif match_filter == "below40":

        query += """
            AND final_match < %s
        """

        values.append(40)

    # -----------------------------------------------------
    # Order
    # -----------------------------------------------------

    query += """
        ORDER BY created_at DESC
    """

    cursor.execute(query, values)

    resumes = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "dashboard.html",

        resumes=resumes,

        total_resumes=statistics["total_resumes"],

        average_score=float(
            statistics["average_score"] or 0
        ),

        average_skill_match=float(
            statistics["average_skill_match"] or 0
        ),

        average_ai_match=float(
            statistics["average_ai_match"] or 0
        ),

        average_match=float(
            statistics["average_match"] or 0
        ),

        highest_match=float(
            statistics["highest_match"] or 0
        ),

        search=search,

        match_filter=match_filter
    )


# =========================================================
# HELPER FUNCTION
# =========================================================

def get_resume(resume_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT *
        FROM resume_analysis
        WHERE id = %s
    """, (resume_id,))

    resume = cursor.fetchone()

    cursor.close()
    connection.close()

    return resume


# =========================================================
# CONVERT SKILLS
# =========================================================

def get_skills(resume):

    if resume["matched_skills"]:

        matched_skills = [
            skill.strip()
            for skill in resume["matched_skills"].split(",")
            if skill.strip()
        ]

    else:

        matched_skills = []


    if resume["missing_skills"]:

        missing_skills = [
            skill.strip()
            for skill in resume["missing_skills"].split(",")
            if skill.strip()
        ]

    else:

        missing_skills = []


    if resume["recommendations"]:

        recommendations = [
            recommendation.strip()
            for recommendation in resume["recommendations"].split(",")
            if recommendation.strip()
        ]

    else:

        recommendations = []


    return (
        matched_skills,
        missing_skills,
        recommendations
    )


# =========================================================
# VIEW RESUME DETAILS
# =========================================================

@app.route("/resume/<int:resume_id>")
def resume_details(resume_id):

    resume = get_resume(resume_id)

    if resume is None:

        return "Resume analysis not found", 404


    (
        matched_skills,
        missing_skills,
        recommendations
    ) = get_skills(resume)


    return render_template(
        "result.html",

        resume_id=resume_id,

        name=resume["candidate_name"],
        email=resume["email"],
        phone=resume["phone"],

        skill_count=len(matched_skills),

        score=float(resume["resume_score"] or 0),

        match_percentage=float(
            resume["skill_match"] or 0
        ),

        ai_match_percentage=float(
            resume["ai_match"] or 0
        ),

        final_match_percentage=float(
            resume["final_match"] or 0
        ),

        matched_skills=matched_skills,

        missing_skills=missing_skills,

        recommendations=recommendations
    )


# =========================================================
# ATS REPORT
# =========================================================

@app.route("/resume/<int:resume_id>/ats")
def ats_report(resume_id):

    resume = get_resume(resume_id)

    if resume is None:

        return "Resume not found", 404


    (
        matched_skills,
        missing_skills,
        _
    ) = get_skills(resume)


    return render_template(
        "ats_report.html",

        resume=resume,

        matched_skills=matched_skills,

        missing_skills=missing_skills
    )


# =========================================================
# SKILL MATCH REPORT
# =========================================================

@app.route("/resume/<int:resume_id>/skills")
def skill_report(resume_id):

    resume = get_resume(resume_id)

    if resume is None:

        return "Resume not found", 404


    (
        matched_skills,
        missing_skills,
        _
    ) = get_skills(resume)


    return render_template(
        "skill_report.html",

        resume=resume,

        matched_skills=matched_skills,

        missing_skills=missing_skills
    )


# =========================================================
# AI SEMANTIC MATCH REPORT
# =========================================================

@app.route("/resume/<int:resume_id>/ai")
def ai_report(resume_id):

    resume = get_resume(resume_id)

    if resume is None:

        return "Resume not found", 404


    return render_template(
        "ai_report.html",

        resume=resume
    )


# =========================================================
# FINAL JOB MATCH REPORT
# =========================================================

@app.route("/resume/<int:resume_id>/match")
def match_report(resume_id):

    resume = get_resume(resume_id)

    if resume is None:

        return "Resume not found", 404


    return render_template(
        "match_report.html",

        resume=resume
    )


# =========================================================
# UPLOAD AND ANALYZE RESUME
# =========================================================

@app.route("/upload", methods=["POST"])
def upload():

    # -----------------------------------------------------
    # Check File
    # -----------------------------------------------------

    if "resume" not in request.files:

        return "No file uploaded", 400


    file = request.files["resume"]


    if file.filename == "":

        return "No file selected", 400


    # -----------------------------------------------------
    # Check Job Description
    # -----------------------------------------------------

    job_description = request.form.get(
        "job_description",
        ""
    ).strip()


    if not job_description:

        return "Job description is required", 400


    # -----------------------------------------------------
    # Check PDF
    # -----------------------------------------------------

    if not file.filename.lower().endswith(".pdf"):

        return "Please upload a PDF resume", 400


    # -----------------------------------------------------
    # Secure File Name
    # -----------------------------------------------------

    filename = secure_filename(file.filename)


    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )


    file.save(file_path)


    # =====================================================
    # STEP 1
    # Extract Resume Text
    # =====================================================

    resume_text = extract_text_from_pdf(
        file_path
    )


    cleaned_text = clean_text(
        resume_text
    )


    if not cleaned_text:

        return "Could not extract text from the resume", 400


    # =====================================================
    # STEP 2
    # Candidate Information
    # =====================================================

    name = extract_name(
        cleaned_text
    )


    email = extract_email(
        cleaned_text
    )


    phone = extract_phone(
        cleaned_text
    )


    # =====================================================
    # STEP 3
    # Extract Skills
    # =====================================================

    skills = extract_skills(
        cleaned_text
    )


    # =====================================================
    # STEP 4
    # ATS SCORE
    # =====================================================

    score = calculate_resume_score(
        cleaned_text,
        skills
    )


    # =====================================================
    # STEP 5
    # SKILL MATCH
    # =====================================================

    (
        match_percentage,
        matched_skills,
        missing_skills
    ) = match_job_description(
        skills,
        job_description
    )


    # =====================================================
    # STEP 6
    # AI SEMANTIC MATCH
    # =====================================================

    ai_match_percentage = calculate_semantic_match(
        cleaned_text,
        job_description
    )


    # =====================================================
    # STEP 7
    # FINAL MATCH
    # =====================================================

    final_match_percentage = calculate_final_match(
        match_percentage,
        ai_match_percentage
    )


    # =====================================================
    # STEP 8
    # RECOMMENDATIONS
    # =====================================================

    recommendations = generate_recommendations(
        missing_skills
    )


    # =====================================================
    # CONVERT NUMPY VALUES
    # =====================================================

    score = float(score)

    match_percentage = float(
        match_percentage
    )

    ai_match_percentage = float(
        ai_match_percentage
    )

    final_match_percentage = float(
        final_match_percentage
    )


    # =====================================================
    # LIMIT VALUES BETWEEN 0 AND 100
    # =====================================================

    score = max(
        0,
        min(100, score)
    )

    match_percentage = max(
        0,
        min(100, match_percentage)
    )

    ai_match_percentage = max(
        0,
        min(100, ai_match_percentage)
    )

    final_match_percentage = max(
        0,
        min(100, final_match_percentage)
    )


    # =====================================================
    # SAVE TO MYSQL
    # =====================================================

    connection = get_connection()

    cursor = connection.cursor()


    query = """
        INSERT INTO resume_analysis
        (
            candidate_name,
            email,
            phone,
            job_description,
            resume_score,
            skill_match,
            ai_match,
            final_match,
            matched_skills,
            missing_skills,
            recommendations
        )
        VALUES
        (
            %s, %s, %s, %s, %s, %s,
            %s, %s, %s, %s, %s
        )
    """


    values = (

        name,

        email,

        phone,

        job_description,

        score,

        match_percentage,

        ai_match_percentage,

        final_match_percentage,

        ", ".join(matched_skills),

        ", ".join(missing_skills),

        ", ".join(recommendations)
    )


    cursor.execute(
        query,
        values
    )


    connection.commit()


    resume_id = cursor.lastrowid


    cursor.close()

    connection.close()


    # =====================================================
    # RESULT PAGE
    # =====================================================

    return render_template(

        "result.html",

        resume_id=resume_id,

        name=name,

        email=email,

        phone=phone,

        skills=skills,

        skill_count=len(skills),

        score=score,

        match_percentage=match_percentage,

        ai_match_percentage=ai_match_percentage,

        final_match_percentage=final_match_percentage,

        matched_skills=matched_skills,

        missing_skills=missing_skills,

        recommendations=recommendations
    )


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )