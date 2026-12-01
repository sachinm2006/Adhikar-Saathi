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
    FALLBACK_RESPONSE,
    retrieve_verified_context,
    get_lang_code,
)
from slm_bridge import (
    check_slm_status,
    query_slm_with_rag,
    transcribe_audio_file,
    synthesize_speech_audio,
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
    """Process citizen queries using Verified RAG + fine-tuned Adhikar Saathi SLM (with API/static failover)."""
    if request.method == "GET":
        return jsonify({
            "status": "healthy",
            "service": "Adhikar Saathi Query Engine",
            "motto": "Know your rights. Find your next step."
        })

    data = request.get_json(silent=True) or {}
    query = (data.get("query") or "").strip()
    category = data.get("category", "All Topics")
    language = data.get("language", "English")
    api_key = (data.get("api_key") or request.headers.get("X-Voice-Api-Key") or "").strip() or None
    provider = (data.get("provider") or "").strip() or None

    if not query:
        return jsonify({"status": "error", "message": "Query cannot be empty"}), 400

    kb_resp = generate_response(query=query, category_filter=category, language=language)
    rag_ctx = retrieve_verified_context(query, category_filter=category, language=language)

    if kb_resp.get("status") == "verified":
        slm_reply, engine_used = query_slm_with_rag(
            user_message=query,
            rag_context=rag_ctx,
            language=language,
            api_key=api_key,
            provider=provider,
            mode="consultation",
        )
        enriched = dict(kb_resp)
        enriched["static_summary"] = kb_resp.get("simple_explanation", "")
        if slm_reply:
            enriched["simple_explanation"] = slm_reply
            enriched["engine"] = engine_used
        else:
            enriched["engine"] = "verified-statutory-engine"
        enriched["slm_active"] = bool(engine_used and engine_used.startswith("slm:"))
        enriched["ai_active"] = bool(slm_reply)
        return jsonify(enriched)

    if rag_ctx.get("matched") or rag_ctx.get("general_legal"):
        slm_reply, engine_used = query_slm_with_rag(
            user_message=query,
            rag_context=rag_ctx,
            language=language,
            api_key=api_key,
            provider=provider,
            mode="consultation",
        )
        if rag_ctx.get("matched") or slm_reply:
            return jsonify({
                "status": "verified",
                "id": "RAG-SLM",
                "matched_topic": rag_ctx.get("matched_topic") or "Citizen Statutory Advisory",
                "category": category if category != "All Topics" else "Statutory Rights & Legal Aid",
                "title": rag_ctx.get("matched_topic") or "Adhikar Saathi Statutory Consultation",
                "legal_basis": rag_ctx.get("legal_basis") or "Constitution of India & Statutory Acts (India Code)",
                "simple_explanation": slm_reply or rag_ctx.get("fallback_speech", ""),
                "static_summary": rag_ctx.get("fallback_speech", ""),
                "key_rights": [
                    "Citizens can seek free legal representation under Article 39A & Legal Services Authorities Act Section 12.",
                    "Always preserve written communications, receipts, medical/police memos, or transaction IDs cleanly.",
                ],
                "practical_next_steps": [
                    f"Call official helpline {rag_ctx.get('helpline', '15100')} for immediate guidance.",
                    "Visit your nearest District Legal Services Authority (DLSA) inside the District Court complex.",
                ],
                "helpline": rag_ctx.get("helpline", "15100"),
                "source": rag_ctx.get("source") or {"name": "NALSA & India Code", "url": "https://nalsa.gov.in", "verified_date": "December 2026"},
                "confidence_score": 0.90 if rag_ctx.get("matched") else 0.78,
                "engine": engine_used or "verified-statutory-engine",
                "slm_active": bool(engine_used and engine_used.startswith("slm:")),
                "ai_active": bool(slm_reply),
            })

    return jsonify(FALLBACK_RESPONSE)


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


@app.route("/api/slm-status", methods=["GET", "POST"])
@app.route("/api/index/api/slm-status", methods=["GET", "POST"])
def slm_status():
    """Report availability of Ollama SLM, faster-whisper STT, and Voice API Key."""
    data = request.get_json(silent=True) or {}
    api_key = (data.get("api_key") or request.headers.get("X-Voice-Api-Key") or "").strip() or None
    provider = (data.get("provider") or request.args.get("provider") or "").strip() or None
    return jsonify(check_slm_status(custom_api_key=api_key, custom_provider=provider))


@app.route("/api/voice-chat", methods=["POST"])
@app.route("/api/index/api/voice-chat", methods=["POST"])
def voice_chat():
    """
    Conversational Voice-to-Voice legal assistant endpoint.
    Grounds response in verified statutory RAG context and synthesizes reply via
    the fine-tuned Adhikar Saathi SLM first, falling back to configured Voice API Key
    or deterministic statutory engine cleanly.
    """
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or data.get("query") or "").strip()
    language = data.get("language", "English")
    category = data.get("category", "All Topics")
    history = data.get("history") or []
    api_key = (data.get("api_key") or request.headers.get("X-Voice-Api-Key") or "").strip() or None
    provider = (data.get("provider") or "").strip() or None

    if not message:
        return jsonify({"status": "error", "message": "Voice message cannot be empty"}), 400

    rag_ctx = retrieve_verified_context(message, category_filter=category, language=language)
    slm_reply, engine_used = query_slm_with_rag(
        user_message=message,
        rag_context=rag_ctx,
        language=language,
        history=history,
        api_key=api_key,
        provider=provider,
        mode="voice",
    )

    if slm_reply:
        reply_text = slm_reply
        engine = engine_used or "slm:adhikar-saathi"
    else:
        reply_text = rag_ctx["fallback_speech"]
        engine = "verified-statutory-engine"

    return jsonify({
        "status": rag_ctx["status"],
        "reply": reply_text,
        "engine": engine,
        "slm_active": bool(engine.startswith("slm:")),
        "ai_active": bool(slm_reply),
        "speech_locale": rag_ctx["speech_locale"],
        "lang_code": rag_ctx["lang_code"],
        "matched_topic": rag_ctx["matched_topic"],
        "legal_basis": rag_ctx["legal_basis"],
        "helpline": rag_ctx["helpline"],
        "source": rag_ctx["source"],
    })


@app.route("/api/stt", methods=["POST"])
@app.route("/api/index/api/stt", methods=["POST"])
def speech_to_text():
    """Speech-to-text endpoint via Voice API Key (Gemini/Groq/OpenAI) or local faster-whisper."""
    if "audio" not in request.files:
        return jsonify({"available": True, "error": "No audio file uploaded"}), 400

    audio_file = request.files["audio"]
    language = request.form.get("language", "English")
    api_key = (request.form.get("api_key") or request.headers.get("X-Voice-Api-Key") or "").strip() or None
    provider = (request.form.get("provider") or "").strip() or None
    lang_code = get_lang_code(language)
    audio_bytes = audio_file.read()
    filename = audio_file.filename or "recording.webm"
    _, ext = os.path.splitext(filename)
    mime_type = audio_file.mimetype or "audio/webm"

    result = transcribe_audio_file(
        audio_bytes,
        lang_code=lang_code,
        suffix=ext or ".webm",
        mime_type=mime_type,
        api_key=api_key,
        provider=provider,
    )
    if not result.get("available"):
        return jsonify(result), 501
    return jsonify(result)


@app.route("/api/tts", methods=["POST"])
@app.route("/api/index/api/tts", methods=["POST"])
def text_to_speech():
    """Optional Neural Text-to-Speech endpoint powered by Gemini TTS / OpenAI TTS API keys."""
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    language = data.get("language", "English")
    api_key = (data.get("api_key") or request.headers.get("X-Voice-Api-Key") or "").strip() or None
    provider = (data.get("provider") or "").strip() or None

    if not text:
        return jsonify({"available": False, "error": "Text is empty"}), 400

    res = synthesize_speech_audio(text=text, language=language, api_key=api_key, provider=provider)
    return jsonify(res)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"Starting Adhikar Saathi Flask app on port {port}...")
    app.run(host="0.0.0.0", port=port, debug=True)
