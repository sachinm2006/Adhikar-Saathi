"""
Adhikar Saathi (अधिकार साथी) - Web Application & Vercel WSGI Entrypoint
Motto: "Know your rights. Find your next step."

Academic Context:
RV Institute of Technology and Management (RVITM), Bengaluru
Department of Electronics and Communication Engineering (ECE), Semester III
"""

import os
from flask import Flask, render_template, request, jsonify
from adhikar_core import (
    load_knowledge_base,
    generate_response,
    get_all_categories,
    EMERGENCY_HELPLINES,
    MYTHS_DATA,
    QUIZ_QUESTIONS,
    KARNATAKA_DLSA_LOCATIONS,
    FALLBACK_RESPONSE
)

# Top-level WSGI entrypoint required by Vercel
app = Flask(__name__, template_folder="templates")


@app.route("/")
@app.route("/app.py")
def home():
    """Render the main Adhikar Saathi application interface with full features."""
    topics = load_knowledge_base()
    categories = get_all_categories()
    return render_template(
        "index.html",
        topics=topics,
        categories=categories,
        helplines=EMERGENCY_HELPLINES,
        myths=MYTHS_DATA,
        quiz=QUIZ_QUESTIONS,
        dlsa_locations=KARNATAKA_DLSA_LOCATIONS
    )


@app.route("/api/query", methods=["POST"])
@app.route("/app.py/api/query", methods=["POST"])
def query_rights():
    """Process citizen queries against the verified knowledge base."""
    data = request.get_json(silent=True) or {}
    query = data.get("query", "").strip()
    category = data.get("category", "All Topics")
    language = data.get("language", "English")

    if not query:
        return jsonify({"status": "error", "message": "Query cannot be empty"}), 400

    response = generate_response(
        query=query,
        category_filter=category,
        language=language
    )
    return jsonify(response)


@app.route("/api/topics", methods=["GET"])
@app.route("/app.py/api/topics", methods=["GET"])
def get_topics():
    """Return all curated statutory topics."""
    topics = load_knowledge_base()
    return jsonify(topics)


@app.route("/api/helplines", methods=["GET"])
@app.route("/app.py/api/helplines", methods=["GET"])
def get_helplines():
    """Return emergency helplines directory."""
    return jsonify(EMERGENCY_HELPLINES)


@app.route("/api/myths", methods=["GET"])
@app.route("/app.py/api/myths", methods=["GET"])
def get_myths():
    """Return myth vs reality flashcards."""
    return jsonify(MYTHS_DATA)


@app.route("/api/quiz", methods=["GET"])
@app.route("/app.py/api/quiz", methods=["GET"])
def get_quiz():
    """Return quiz questions."""
    return jsonify(QUIZ_QUESTIONS)


@app.route("/api/dlsa", methods=["GET"])
@app.route("/app.py/api/dlsa", methods=["GET"])
def get_dlsa():
    """Return Karnataka DLSA locations directory."""
    return jsonify(KARNATAKA_DLSA_LOCATIONS)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Adhikar Saathi Flask app on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=True)
