
import os
import re
import io
import uuid
import json
from datetime import datetime

from flask import (
    Flask, render_template, request, redirect,
    url_for, send_file, session, jsonify
)
from werkzeug.utils import secure_filename

from pypdf import PdfReader
from docx import Document

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

app = Flask(__name__)
app.secret_key = "aurvex_career_intelligence_secret_key"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
DATA_FOLDER = os.path.join(BASE_DIR, "data")

STUDENT_FILE = os.path.join(DATA_FOLDER, "students.json")
PROOF_FILE = os.path.join(DATA_FOLDER, "proof_submissions.json")
RESUME_HISTORY_FILE = os.path.join(DATA_FOLDER, "resume_history.json")
PERFORMANCE_FILE = os.path.join(DATA_FOLDER, "performance.json")

ALLOWED_EXTENSIONS = {"pdf", "docx"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(DATA_FOLDER, exist_ok=True)


# --------------------------------------------------
# SKILLS AND CAREER REQUIREMENTS
# --------------------------------------------------

SKILLS = [
    "Python", "Java", "C++", "HTML", "CSS", "JavaScript",
    "Flask", "SQL", "Machine Learning", "Artificial Intelligence",
    "Data Analysis", "React", "Django", "Git", "Excel"
]

CAREER_REQUIREMENTS = {
    "Python Developer": ["Python", "Flask", "SQL", "Git"],
    "AI Engineer": [
        "Python", "Artificial Intelligence",
        "Machine Learning", "Data Analysis"
    ],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React"],
    "Data Analyst": ["Python", "SQL", "Excel", "Data Analysis"]
}

CAREER_PROJECTS = {
    "Python Developer": "Build a Python-based task management application.",
    "AI Engineer": "Build a machine learning-based prediction project.",
    "Web Developer": "Create a responsive website using HTML, CSS and JavaScript.",
    "Data Analyst": "Create a data analysis dashboard using Python and Excel."
}

SKILL_TIPS = {
    "Python": "Practice Python programming and build small applications.",
    "Flask": "Learn Flask routing, templates and API development.",
    "SQL": "Practice database queries and database management.",
    "Git": "Learn version control using Git and GitHub.",
    "Artificial Intelligence": "Study AI fundamentals and practical applications.",
    "Machine Learning": "Learn model training, testing and evaluation.",
    "Data Analysis": "Practice data cleaning and data visualization.",
    "HTML": "Learn semantic HTML and page structure.",
    "CSS": "Practice layouts, styling and responsive design.",
    "JavaScript": "Learn JavaScript fundamentals and DOM manipulation.",
    "React": "Practice building reusable React components.",
    "Excel": "Practice formulas, charts and data organization."
}


# --------------------------------------------------
# INTERVIEW EVALUATION KEYWORDS
# --------------------------------------------------

INTERVIEW_KEYWORDS = {
    "What is Python?": [
        "high-level", "interpreted", "programming language", "syntax"
    ],
    "What is a Python list?": [
        "ordered", "mutable", "collection", "values"
    ],
    "What is the difference between a list and a tuple?": [
        "mutable", "immutable"
    ],
    "What is Artificial Intelligence?": [
        "computing", "systems", "human intelligence", "tasks"
    ],
    "What is Machine Learning?": [
        "AI", "learn", "patterns", "data", "predictions"
    ],
    "What is a training dataset?": [
        "data", "teach", "model", "patterns"
    ],
    "What is HTML?": [
        "markup language", "structure", "web pages"
    ],
    "What is CSS?": [
        "style", "web pages", "layout"
    ],
    "What is JavaScript?": [
        "programming language", "interactivity", "dynamic"
    ],
    "What is Data Analysis?": [
        "inspecting", "cleaning", "interpreting", "data"
    ],
    "What is data visualization?": [
        "charts", "graphs", "visual"
    ],
    "What is SQL?": [
        "language", "query", "relational databases"
    ]
}


# --------------------------------------------------
# COMMON HELPER FUNCTIONS
# --------------------------------------------------

def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def extract_resume_text(filepath):
    extension = filepath.rsplit(".", 1)[1].lower()
    text = ""

    if extension == "pdf":
        reader = PdfReader(filepath)

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"

    elif extension == "docx":
        document = Document(filepath)

        for paragraph in document.paragraphs:
            text += paragraph.text + "\n"

    return text


def detect_skills(resume_text):
    detected = []
    resume_lower = resume_text.lower()

    for skill in SKILLS:
        pattern = (
            r"(?<![a-z0-9])"
            + re.escape(skill.lower())
            + r"(?![a-z0-9])"
        )

        if re.search(pattern, resume_lower):
            detected.append(skill)

    return detected


def save_json(filepath, data):
    with open(filepath, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_json(filepath):
    if not os.path.exists(filepath):
        return []

    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


# --------------------------------------------------
# HOME PAGE
# --------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# SKILL UNIVERSE
# --------------------------------------------------

@app.route("/universe")
def universe():
    return render_template("universe.html")


# --------------------------------------------------
# CAREER RECOMMENDATIONS
# --------------------------------------------------

@app.route("/career")
def career():
    return render_template("career.html")


@app.route("/api/recommend-careers", methods=["POST"])
def recommend_careers():

    data = request.get_json(silent=True) or {}

    student_skills = data.get("skills", [])
    student_interests = data.get("interests", [])

    if isinstance(student_skills, str):
        student_skills = student_skills.split(",")

    if isinstance(student_interests, str):
        student_interests = student_interests.split(",")

    student_skills = {
        skill.strip().lower()
        for skill in student_skills
        if isinstance(skill, str) and skill.strip()
    }

    student_interests = {
        interest.strip().lower()
        for interest in student_interests
        if isinstance(interest, str) and interest.strip()
    }

    if not student_skills and not student_interests:
        return jsonify({
            "success": False,
            "message": "Please enter at least one skill or interest."
        }), 400

    career_interests = {
        "Python Developer": ["programming", "software development"],
        "AI Engineer": ["artificial intelligence", "machine learning", "ai"],
        "Web Developer": ["web development", "website design"],
        "Data Analyst": ["data analysis", "data visualization"]
    }

    recommendations = []

    for career_name, required_skills in CAREER_REQUIREMENTS.items():

        matched = [
            skill for skill in required_skills
            if skill.lower() in student_skills
        ]

        missing = [
            skill for skill in required_skills
            if skill.lower() not in student_skills
        ]

        skill_score = len(matched) / len(required_skills) * 70

        interest_match = any(
            interest in student_interests
            for interest in career_interests[career_name]
        )

        final_score = round(
            skill_score + (30 if interest_match else 0)
        )

        recommendations.append({
            "career": career_name,
            "match_percentage": final_score,
            "matched_skills": matched,
            "missing_skills": missing,
            "recommended_project": CAREER_PROJECTS[career_name]
        })

    recommendations.sort(
        key=lambda item: item["match_percentage"],
        reverse=True
    )

    return jsonify({
        "success": True,
        "recommendations": recommendations
    })


# --------------------------------------------------
# SKILL GAP SCANNER
# --------------------------------------------------

@app.route("/scanner")
def scanner():
    return render_template("scanner.html")


# --------------------------------------------------
# PERSONALIZED LEARNING PATH
# --------------------------------------------------

@app.route("/missions")
def missions():
    return render_template("missions.html")


@app.route("/api/learning-path", methods=["POST"])
def generate_learning_path():

    data = request.get_json(silent=True) or {}

    career_name = data.get("career", "").strip()
    student_skills = data.get("skills", [])

    if isinstance(student_skills, str):
        student_skills = student_skills.split(",")

    if career_name not in CAREER_REQUIREMENTS:
        return jsonify({
            "success": False,
            "message": "Please select a valid career."
        }), 400

    student_skills = {
        skill.strip().lower()
        for skill in student_skills
        if isinstance(skill, str) and skill.strip()
    }

    missing_skills = [
        skill for skill in CAREER_REQUIREMENTS[career_name]
        if skill.lower() not in student_skills
    ]

    learning_path = []

    for number, skill in enumerate(missing_skills, start=1):
        learning_path.append({
            "step": number,
            "skill": skill,
            "tip": SKILL_TIPS.get(
                skill,
                "Study the fundamentals and practise with a small project."
            )
        })

    return jsonify({
        "success": True,
        "career": career_name,
        "learning_path": learning_path,
        "message": (
            "You already have all the listed core skills!"
            if not missing_skills
            else "Your personalized learning path is ready."
        )
    })


# --------------------------------------------------
# RESUME ANALYZER
# --------------------------------------------------

@app.route("/resume", methods=["GET", "POST"])
def resume():

    if request.method == "GET":
        return render_template("resume.html", analysis_done=False)

    if "resume" not in request.files:
        return render_template(
            "resume.html",
            error="Please select a resume file.",
            analysis_done=False
        )

    file = request.files["resume"]

    if file.filename == "":
        return render_template(
            "resume.html",
            error="No file selected.",
            analysis_done=False
        )

    if not allowed_file(file.filename):
        return render_template(
            "resume.html",
            error="Only PDF and DOCX files are supported.",
            analysis_done=False
        )

    career_mapping = {
        "python": "Python Developer",
        "ai": "AI Engineer",
        "web": "Web Developer",
        "data": "Data Analyst"
    }

    career_name = career_mapping.get(
        request.form.get("career", "python"),
        "Python Developer"
    )

    filename = secure_filename(file.filename)
    unique_filename = str(uuid.uuid4()) + "_" + filename
    filepath = os.path.join(UPLOAD_FOLDER, unique_filename)

    file.save(filepath)

    try:
        resume_text = extract_resume_text(filepath)

        if not resume_text.strip():
            return render_template(
                "resume.html",
                error="Could not extract text. Please upload a text-based PDF or DOCX.",
                analysis_done=False
            )

        detected_skills = detect_skills(resume_text)
        required_skills = CAREER_REQUIREMENTS[career_name]

        matched_skills = [
            skill for skill in required_skills
            if skill in detected_skills
        ]

        missing_skills = [
            skill for skill in required_skills
            if skill not in detected_skills
        ]

        match_percentage = round(
            len(matched_skills) / len(required_skills) * 100
        )

        improvement_plan = [
            {
                "skill": skill,
                "tip": SKILL_TIPS.get(
                    skill,
                    "Learn this skill through practical exercises and projects."
                )
            }
            for skill in missing_skills
        ]

        recommended_project = CAREER_PROJECTS[career_name]

        analysis = {
            "career_name": career_name,
            "match_percentage": match_percentage,
            "detected_skills": detected_skills,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "improvement_plan": improvement_plan,
            "recommended_project": recommended_project
        }

        session["resume_analysis"] = analysis

        history = load_json(RESUME_HISTORY_FILE)

        history.append({
            "id": str(uuid.uuid4()),
            "filename": filename,
            "career": career_name,
            "match_percentage": match_percentage,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        })

        save_json(RESUME_HISTORY_FILE, history)

        return render_template(
            "resume.html",
            analysis_done=True,
            **analysis
        )

    except Exception as error:
        print("Resume analysis error:", error)

        return render_template(
            "resume.html",
            error="Unable to analyze this file. Please check the file and try again.",
            analysis_done=False
        )

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


# --------------------------------------------------
# RESUME ANALYSIS PDF REPORT
# --------------------------------------------------

@app.route("/download-report")
def download_report():

    analysis = session.get("resume_analysis")

    if not analysis:
        return redirect(url_for("resume"))

    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4
    y = height - 60

    pdf.setTitle("AURVEX Resume Analysis Report")
    pdf.setFont("Helvetica-Bold", 20)
    pdf.drawString(50, y, "AURVEX")

    y -= 30
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, "Resume Analysis Report")

    y -= 35
    pdf.setFont("Helvetica", 11)

    pdf.drawString(50, y, "Career: " + str(analysis["career_name"]))
    y -= 22

    pdf.drawString(
        50, y,
        "Career Match: " + str(analysis["match_percentage"]) + "%"
    )
    y -= 35

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Detected Skills")
    y -= 20

    pdf.setFont("Helvetica", 10)

    for skill in analysis["detected_skills"]:
        if y < 70:
            pdf.showPage()
            y = height - 60
            pdf.setFont("Helvetica", 10)

        pdf.drawString(65, y, "- " + skill)
        y -= 16

    y -= 15

    if y < 100:
        pdf.showPage()
        y = height - 60

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Missing Skills")
    y -= 20

    pdf.setFont("Helvetica", 10)

    if analysis["missing_skills"]:
        for skill in analysis["missing_skills"]:
            if y < 70:
                pdf.showPage()
                y = height - 60
                pdf.setFont("Helvetica", 10)

            pdf.drawString(65, y, "- " + skill)
            y -= 16
    else:
        pdf.drawString(65, y, "No missing skills in this checklist.")
        y -= 16

    y -= 15

    if y < 100:
        pdf.showPage()
        y = height - 60

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Improvement Plan")
    y -= 20

    pdf.setFont("Helvetica", 10)

    if analysis["improvement_plan"]:
        for item in analysis["improvement_plan"]:
            if y < 70:
                pdf.showPage()
                y = height - 60
                pdf.setFont("Helvetica", 10)

            pdf.drawString(
                65, y,
                "- " + item["skill"] + ": " + item["tip"][:75]
            )
            y -= 18
    else:
        pdf.drawString(65, y, "Keep developing your existing skills.")
        y -= 18

    y -= 15

    if y < 80:
        pdf.showPage()
        y = height - 60

    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Recommended Project")
    y -= 20

    pdf.setFont("Helvetica", 10)
    pdf.drawString(65, y, analysis["recommended_project"][:100])
    y -= 40

    pdf.setFont("Helvetica-Oblique", 9)
    pdf.drawString(
        50, y,
        "Note: This report uses keyword-based skill matching."
    )

    pdf.save()
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="AURVEX_Resume_Report.pdf",
        mimetype="application/pdf"
    )


# --------------------------------------------------
# PROOF OF SKILL
# --------------------------------------------------

@app.route("/proof")
def proof():
    return render_template("proof.html")


@app.route("/api/submit-proof", methods=["POST"])
def submit_proof():

    data = request.get_json(silent=True) or {}

    project_name = data.get("projectName", "").strip()
    skill_name = data.get("skillName", "").strip()
    description = data.get("description", "").strip()
    project_link = data.get("projectLink", "").strip()

    if not all([project_name, skill_name, description]):
        return jsonify({
            "success": False,
            "message": "Please complete all required fields."
        }), 400

    submissions = load_json(PROOF_FILE)

    submission = {
        "id": str(uuid.uuid4()),
        "projectName": project_name,
        "skillName": skill_name,
        "description": description,
        "projectLink": project_link,
        "status": "Pending Review",
        "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M")
    }

    submissions.append(submission)
    save_json(PROOF_FILE, submissions)

    return jsonify({
        "success": True,
        "message": "Project evidence saved successfully! Status: Pending Review."
    })


# --------------------------------------------------
# STUDENT PERFORMANCE PAGE
# --------------------------------------------------

@app.route("/performance")
def performance():
    students_list = load_json(STUDENT_FILE)

    return render_template(
        "performance.html",
        students=students_list
    )


# --------------------------------------------------
# SAVE PERFORMANCE API
# --------------------------------------------------

@app.route("/api/save-performance", methods=["POST"])
def save_performance():

    data = request.get_json(silent=True) or {}

    student_id = str(data.get("student_id", "")).strip()

    students = load_json(STUDENT_FILE)

    student = next(
        (s for s in students if str(s.get("id")) == student_id),
        None
    )

    if not student:
        return jsonify({
            "error": "Please select a registered student."
        }), 400

    try:
        score = float(data.get("score"))
        attendance = float(data.get("attendance"))
        assignments = float(data.get("assignments"))

        if not all(
            0 <= value <= 100
            for value in [score, attendance, assignments]
        ):
            raise ValueError

    except (TypeError, ValueError):
        return jsonify({
            "error": "Enter valid values between 0 and 100."
        }), 400

    performance_score = round(
        score * 0.5 + attendance * 0.2 + assignments * 0.3,
        2
    )

    if performance_score >= 80:
        category = "High Performance"
    elif performance_score >= 60:
        category = "Moderate Performance"
    else:
        category = "Needs Improvement"

    history = load_json(PERFORMANCE_FILE)

    record = {
        "id": str(uuid.uuid4()),
        "student_id": student_id,
        "student_name": student.get("name", ""),
        "exam_score": score,
        "attendance": attendance,
        "assignments": assignments,
        "performance": performance_score,
        "category": category,
        "created_at": datetime.now().isoformat()
    }

    history.append(record)

    try:
        save_json(PERFORMANCE_FILE, history)
    except OSError:
        return jsonify({
            "error": "Unable to save performance history."
        }), 500

    return jsonify({
        "success": True,
        "message": "Performance saved successfully!",
        "performance": performance_score,
        "category": category
    })


# --------------------------------------------------
# PERFORMANCE HISTORY PAGE
# --------------------------------------------------

@app.route("/performance-history")
def performance_history():

    records = load_json(PERFORMANCE_FILE)

    return render_template(
        "performance_history.html",
        records=records
    )
# --------------------------------------------------
# ADMISSION ASSISTANT
# --------------------------------------------------

@app.route("/admission")
def admission():
    return render_template("admission.html")


# --------------------------------------------------
# INTERVIEW PREPARATION
# --------------------------------------------------

@app.route("/interview")
def interview():
    return render_template("interview.html")


# --------------------------------------------------
# INTERVIEW ANSWER EVALUATION API
# --------------------------------------------------

@app.route("/api/evaluate-interview", methods=["POST"])
def evaluate_interview():

    data = request.get_json(silent=True) or {}

    question = data.get("question", "")
    answer = data.get("answer", "")

    if not isinstance(question, str) or not isinstance(answer, str):
        return jsonify({
            "success": False,
            "message": "Invalid question or answer."
        }), 400

    question = question.strip()
    answer = answer.strip()

    if not question or not answer:
        return jsonify({
            "success": False,
            "message": "Please provide both a question and an answer."
        }), 400

    keywords = INTERVIEW_KEYWORDS.get(question)

    if not keywords:
        return jsonify({
            "success": False,
            "message": "This interview question is not supported."
        }), 400

    answer_lower = answer.lower()

    matched_keywords = [
        keyword for keyword in keywords
        if keyword.lower() in answer_lower
    ]

    missing_keywords = [
        keyword for keyword in keywords
        if keyword.lower() not in answer_lower
    ]

    score = round(len(matched_keywords) / len(keywords) * 100)

    suggestions = []

    if missing_keywords:
        suggestions.append(
            "Try including these important concepts: "
            + ", ".join(missing_keywords) + "."
        )

    if len(answer.split()) < 10:
        suggestions.append(
            "Expand your answer with a little more explanation."
        )

    if not suggestions:
        suggestions.append(
            "Good coverage! Try adding a practical example to make your answer stronger."
        )

    if score >= 80:
        feedback_level = "Strong keyword coverage"
    elif score >= 50:
        feedback_level = "Moderate keyword coverage"
    else:
        feedback_level = "Needs improvement"

    return jsonify({
        "success": True,
        "score": score,
        "feedback_level": feedback_level,
        "matched_keywords": matched_keywords,
        "missing_keywords": missing_keywords,
        "suggestions": suggestions,
        "message": (
            "Your answer has been evaluated using keyword coverage. "
            "This is a rule-based practice assessment, not an AI "
            "understanding of answer quality."
        )
    })


# --------------------------------------------------
# SMART STUDENT MANAGEMENT
# --------------------------------------------------

@app.route("/students", methods=["GET", "POST"])
def students():

    if request.method == "POST":

        data = request.get_json(silent=True) or {}

        name = data.get("name", "")
        email = data.get("email", "")
        department = data.get("department", "")
        semester = data.get("semester", "")
        skills = data.get("skills", "")
        interests = data.get("interests", "")

        fields = [name, email, department, semester, skills, interests]

        if not all(isinstance(value, str) for value in fields):
            return jsonify({
                "success": False,
                "message": "Invalid student details."
            }), 400

        name = name.strip()
        email = email.strip()
        department = department.strip()
        semester = semester.strip()
        skills = skills.strip()
        interests = interests.strip()

        if not all([name, email, department, semester]):
            return jsonify({
                "success": False,
                "message": "Please complete all required fields."
            }), 400

        if "@" not in email or "." not in email:
            return jsonify({
                "success": False,
                "message": "Please enter a valid email address."
            }), 400

        students_list = load_json(STUDENT_FILE)

        student = {
            "id": str(uuid.uuid4()),
            "name": name,
            "email": email,
            "department": department,
            "semester": semester,
            "skills": skills,
            "interests": interests,
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M")
        }

        students_list.append(student)
        save_json(STUDENT_FILE, students_list)

        return jsonify({
            "success": True,
            "message": "Student profile saved successfully!"
        })

    students_list = load_json(STUDENT_FILE)

    return render_template(
        "students.html",
        students=students_list
    )


# --------------------------------------------------
# EDIT STUDENT RECORD API
# --------------------------------------------------

@app.route("/api/edit-student", methods=["POST"])
def edit_student():

    data = request.get_json(silent=True) or {}

    student_id = data.get("id", "")
    name = data.get("name", "")
    email = data.get("email", "")
    department = data.get("department", "")
    semester = data.get("semester", "")
    skills = data.get("skills", "")
    interests = data.get("interests", "")

    fields = [
        student_id, name, email, department,
        semester, skills, interests
    ]

    if not all(isinstance(value, str) for value in fields):
        return jsonify({
            "success": False,
            "message": "Invalid student details."
        }), 400

    student_id = student_id.strip()
    name = name.strip()
    email = email.strip()
    department = department.strip()
    semester = semester.strip()
    skills = skills.strip()
    interests = interests.strip()

    if not student_id or not all([name, email, department, semester]):
        return jsonify({
            "success": False,
            "message": "Please complete all required fields."
        }), 400

    if "@" not in email or "." not in email:
        return jsonify({
            "success": False,
            "message": "Please enter a valid email address."
        }), 400

    students_list = load_json(STUDENT_FILE)
    student_found = False

    for student in students_list:
        if student.get("id") == student_id:
            student.update({
                "name": name,
                "email": email,
                "department": department,
                "semester": semester,
                "skills": skills,
                "interests": interests,
                "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M")
            })
            student_found = True
            break

    if not student_found:
        return jsonify({
            "success": False,
            "message": "Student record not found."
        }), 404

    save_json(STUDENT_FILE, students_list)

    return jsonify({
        "success": True,
        "message": "Student record updated successfully!"
    })


# --------------------------------------------------
# DELETE STUDENT RECORD API
# --------------------------------------------------

@app.route("/api/delete-student", methods=["POST"])
def delete_student():

    data = request.get_json(silent=True) or {}
    student_id = data.get("id", "")

    if not isinstance(student_id, str) or not student_id.strip():
        return jsonify({
            "success": False,
            "message": "Invalid student ID."
        }), 400

    students_list = load_json(STUDENT_FILE)

    updated_students = [
        student for student in students_list
        if student.get("id") != student_id
    ]

    if len(updated_students) == len(students_list):
        return jsonify({
            "success": False,
            "message": "Student record not found."
        }), 404

    save_json(STUDENT_FILE, updated_students)

    return jsonify({
        "success": True,
        "message": "Student record deleted successfully!"
    })


# --------------------------------------------------
# ERROR HANDLING
# --------------------------------------------------

@app.errorhandler(413)
def file_too_large(error):
    return (
        "File is too large. Please upload a file smaller than 5 MB.",
        413
    )


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)
