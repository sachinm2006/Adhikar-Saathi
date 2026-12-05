"""
Adhikar Saathi (अधिकार साथी) - Vercel Serverless Function Entrypoint (query)
Direct endpoint for citizen rights inquiries.
Republic of India • National Statutory Guidance & Legal Literacy Platform
Motto: "Know your rights. Find your next step."
"""

import os
import sys

# Ensure repository root is on sys.path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from flask import Flask, request, jsonify
from app import query_rights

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

    return query_rights()
