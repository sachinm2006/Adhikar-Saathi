"""
Adhikar Saathi (अधिकार साथी) - Vercel Serverless Function Entrypoint (query)
Direct endpoint for citizen rights inquiries.
Motto: "Know your rights. Find your next step."

Academic Context:
RV Institute of Technology and Management (RVITM), Bengaluru
Department of Electronics and Communication Engineering (ECE), Semester III
"""

import os
import sys

# Ensure repository root is on sys.path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from flask import Flask, request, jsonify
from adhikar_core import generate_response

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
@app.route("/api/query", methods=["GET", "POST"])
@app.route("/query", methods=["GET", "POST"])
def handle_query():
    """Handle query requests directly or provide health-check information."""
    if request.method == "GET":
        return jsonify({
            "status": "healthy",
            "service": "Adhikar Saathi Direct Query Engine",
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
