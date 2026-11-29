"""
Adhikar Saathi (अधिकार साथी) - Web Application & Vercel WSGI Entrypoint
Republic of India • National Statutory Guidance & Legal Literacy Platform
Motto: "Know your rights. Find your next step."
"""

import os
from flask import Flask, render_template, request, jsonify
from adhikar_core import (
    load_knowledge_base,
    generate_response,
    get_all_categories,
    EMERGENCY_HELPLINES,
    MYTHS_DATA,
    QUIZ_ROUNDS,
    QUIZ_QUESTIONS,
    NATIONAL_LEGAL_AID_DIRECTORY,
    PAN_INDIA_STATES,
    KARNATAKA_DLSA_LOCATIONS,
    FALLBACK_RESPONSE
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
STATIC_DIR = os.path.join(BASE_DIR, "static")

# Top-level WSGI entrypoint required by Vercel
app = Flask(__name__, template_folder=TEMPLATE_DIR, static_folder=STATIC_DIR)


class VercelPathCorrectionMiddleware:
    """WSGI middleware ensuring proper routing when running under Vercel serverless rewrites."""
    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        orig_uri = (
            environ.get("HTTP_X_FORWARDED_URI") or 
            environ.get("HTTP_X_REAL_REQUEST_URI") or 
            environ.get("RAW_URI") or 
            environ.get("REQUEST_URI")
        )
        if orig_uri:
            clean_path = orig_uri.split("?")[0]
            if clean_path and clean_path != environ.get("PATH_INFO"):
                environ["PATH_INFO"] = clean_path
        return self.wsgi_app(environ, start_response)


app.wsgi_app = VercelPathCorrectionMiddleware(app.wsgi_app)


@app.route("/", methods=["GET", "POST"])
@app.route("/app.py", methods=["GET", "POST"])
@app.route("/api/index", methods=["GET", "POST"])
@app.route("/index", methods=["GET", "POST"])
def home():
    """Render the main Adhikar Saathi application on GET, or process query on POST."""
    if request.method == "POST":
        return query_rights()

    topics = load_knowledge_base()
    categories = get_all_categories()
    return render_template(
        "index.html",
        topics=topics,
        categories=categories,
        helplines=EMERGENCY_HELPLINES,
        myths=MYTHS_DATA,
        quiz_rounds=QUIZ_ROUNDS,
        quiz=QUIZ_QUESTIONS,
        dlsa_locations=NATIONAL_LEGAL_AID_DIRECTORY,
        pan_india_states=PAN_INDIA_STATES
    )


@app.route("/query", methods=["GET", "POST"])
@app.route("/query.py", methods=["GET", "POST"])
@app.route("/api/query", methods=["GET", "POST"])
@app.route("/api/query.py", methods=["GET", "POST"])
@app.route("/app.py/api/query", methods=["GET", "POST"])
@app.route("/api/index/api/query", methods=["GET", "POST"])
@app.route("/api/index/query", methods=["GET", "POST"])
def query_rights():
    """Process citizen queries against the verified knowledge base."""
    if request.method == "GET":
        return jsonify({
            "status": "healthy",
            "service": "Adhikar Saathi Query Engine",
            "motto": "Know your rights. Find your next step."
        })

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
@app.route("/api/index/api/topics", methods=["GET"])
def get_topics():
    """Return all curated statutory topics."""
    topics = load_knowledge_base()
    return jsonify(topics)


@app.route("/api/helplines", methods=["GET"])
@app.route("/api/index/api/helplines", methods=["GET"])
def get_helplines():
    """Return emergency helplines directory."""
    return jsonify(EMERGENCY_HELPLINES)


@app.route("/api/myths", methods=["GET"])
@app.route("/api/index/api/myths", methods=["GET"])
def get_myths():
    """Return myth vs reality flashcards."""
    return jsonify(MYTHS_DATA)


@app.route("/api/quiz", methods=["GET"])
@app.route("/api/index/api/quiz", methods=["GET"])
def get_quiz():
    """Return quiz rounds and questions."""
    return jsonify({
        "rounds": QUIZ_ROUNDS,
        "questions": QUIZ_QUESTIONS,
        "total_questions": len(QUIZ_QUESTIONS),
        "total_rounds": len(QUIZ_ROUNDS)
    })


@app.route("/api/dlsa", methods=["GET"])
@app.route("/api/index/api/dlsa", methods=["GET"])
def get_dlsa():
    """Return Pan-India National Legal Aid and DLSA locations directory."""
    return jsonify({
        "states": PAN_INDIA_STATES,
        "locations": NATIONAL_LEGAL_AID_DIRECTORY,
        "total_centers": len(NATIONAL_LEGAL_AID_DIRECTORY)
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Adhikar Saathi Flask app on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=True)
