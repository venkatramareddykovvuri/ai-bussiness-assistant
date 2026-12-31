
from flask import Flask, render_template, request, jsonify, send_file
import os
import uuid
from dotenv import load_dotenv
from google import genai
from pdf_generator import create_resume
import sqlite3
from datetime import datetime, date

# =====================================
# CONFIGURATION
# =====================================

load_dotenv()

app = Flask(__name__)
# ANALYTICS DATABASE

def init_analytics():
    conn = sqlite3.connect("analytics.db")

    conn.execute("""
        CREATE TABLE IF NOT EXISTS ai_activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


def log_activity(activity, status="success"):
    conn = sqlite3.connect("analytics.db")

    conn.execute(
        "INSERT INTO ai_activity (activity, status, created_at) VALUES (?, ?, ?)",
        (activity, status, datetime.now().isoformat())
    )

    conn.commit()
    conn.close()


init_analytics()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file")

client = genai.Client(api_key=api_key)


# =====================================
# HOME PAGE
# =====================================

@app.route("/")
def home():
    return render_template("index.html")
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")

# =====================================
# AI RESUME BUILDER
# =====================================

@app.route("/resume", methods=["GET", "POST"])
def resume():

    if request.method == "POST":

        data = {
            "name": request.form["name"],
            "email": request.form["email"],
            "phone": request.form["phone"],
            "education": request.form["education"],
            "skills": request.form["skills"],
            "projects": request.form["projects"],
            "objective": request.form["objective"]
        }

        prompt = f"""
        Act as a professional resume writer.

        Create a professional resume summary.
        Improve the career objective and project descriptions.

        Use only the information provided.
        Do not invent qualifications or experience.

        Education: {data['education']}
        Skills: {data['skills']}
        Projects: {data['projects']}
        Career Objective: {data['objective']}

        Return the response in this format:

        PROFESSIONAL SUMMARY:
        [Write summary]

        IMPROVED CAREER OBJECTIVE:
        [Write objective]

        IMPROVED PROJECT DESCRIPTIONS:
        [Write project descriptions]
        """

        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )
            log_activity("AI Chat Assistant", "success")

            data["ai_content"] = response.text

            return render_template(
                "resume_result.html",
                data=data
            )

        except Exception as error:
            return f"Gemini API Error: {error}", 500
        log_activity("AI Chat Assistant", "failed")

    return render_template("resume.html")


# =====================================
# RESUME PDF DOWNLOAD
# =====================================

@app.route("/download-resume", methods=["POST"])
def download_resume():

    data = {
        "name": request.form["name"],
        "email": request.form["email"],
        "phone": request.form["phone"],
        "education": request.form["education"],
        "skills": request.form["skills"],
        "projects": request.form["projects"],
        "ai_content": request.form["ai_content"]
    }

    filename = f"resume_{uuid.uuid4().hex}.pdf"

    create_resume(data, filename)

    return send_file(
        filename,
        as_attachment=True,
        download_name="Professional_Resume.pdf"
    )


# =====================================
# AI SOCIAL MEDIA GENERATOR
# =====================================

@app.route("/social-media", methods=["GET", "POST"])
def social_media():

    generated_content = ""

    if request.method == "POST":

        platform = request.form["platform"]
        language = request.form["language"]
        topic = request.form["topic"]
        content_type = request.form["content_type"]

        prompt = f"""
        You are a professional social media content creator.

        Platform: {platform}
        Language: {language}
        Content Type: {content_type}
        Topic: {topic}

        Generate attractive, creative and engaging content.
        Use appropriate hashtags.
        Write only in the selected language.
        """

        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            generated_content = response.text

        except Exception as error:
            generated_content = f"AI Error: {error}"

    return render_template(
        "social_media.html",
        content=generated_content
    )


# =====================================
# WHATSAPP AI CHATBOT PAGE
# =====================================

@app.route("/whatsapp")
def whatsapp():
    return render_template("whatsapp.html")


# =====================================
# WHATSAPP AI CHAT API
# =====================================

@app.route("/api/chat", methods=["POST"])
def api_chat():

    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "Invalid request"}), 400

        user_message = data.get("message", "").strip()

        if not user_message:
            return jsonify({"error": "Please enter a message"}), 400

        prompt = (
            "You are a professional AI customer support assistant "
            "for a small business. "
            "Be friendly, polite and professional. "
            "Reply in the same language as the customer. "
            "Understand Telugu, English and Telugu written in English letters. "
            "Keep replies simple and helpful. "
            "Never invent prices, stock or delivery dates. "
            "Customer message: " + user_message
        )

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return jsonify({
            "reply": response.text
        })

    except Exception as e:

        print("Chatbot error:", e)

        return jsonify({
            "error": "AI service error. Please try again."
        }), 500

@app.route("/api/analytics")
def api_analytics():

    conn = sqlite3.connect("analytics.db")
    conn.row_factory = sqlite3.Row

    # Total requests
    total = conn.execute(
        "SELECT COUNT(*) FROM ai_activity"
    ).fetchone()[0]

    # Successful requests
    successful = conn.execute(
        "SELECT COUNT(*) FROM ai_activity WHERE status = 'success'"
    ).fetchone()[0]

    # Failed requests
    failed = conn.execute(
        "SELECT COUNT(*) FROM ai_activity WHERE status = 'failed'"
    ).fetchone()[0]

    # Daily activity for the last 7 days
    daily = conn.execute("""
        SELECT DATE(created_at) AS day, COUNT(*) AS requests
        FROM ai_activity
        WHERE DATE(created_at) >= DATE('now', 'localtime', '-6 days')
        GROUP BY DATE(created_at)
        ORDER BY day
    """).fetchall()

    # Recent activity
    recent = conn.execute("""
        SELECT activity, status, created_at
        FROM ai_activity
        ORDER BY id DESC
        LIMIT 10
    """).fetchall()

    conn.close()

    return jsonify({
        "total": total,
        "successful": successful,
        "failed": failed,
        "daily": [dict(row) for row in daily],
        "recent": [dict(row) for row in recent]
    })

# =====================================
# START APPLICATION
# =====================================

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)