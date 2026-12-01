"""
SLM & Local Speech-to-Text Bridge for Adhikar Saathi.
Integrates locally fine-tuned Qwen2.5-1.5B-Instruct (via Ollama) + faster-whisper STT,
with zero external dependency failures when deployed serverless on Vercel.
"""

import json
import os
import tempfile
import urllib.error
import urllib.request
from typing import Dict, List, Optional, Tuple

OLLAMA_BASE_URL = os.environ.get("ADHIKAR_SLM_URL", "http://127.0.0.1:11434").rstrip("/")
SLM_MODEL_NAME = os.environ.get("ADHIKAR_SLM_MODEL", "adhikar-saathi")

SYSTEM_VOICE_PROMPT = (
    "You are Adhikar Saathi (\"Know your rights. Find your next step.\"), a pan-India "
    "citizen legal literacy and statutory guidance voice assistant. Respond warmly, clearly, "
    "and concisely in plain spoken language suitable for voice playback (under 4 short sentences). "
    "Cite only verified Indian statutes, sections, and official helplines from the provided "
    "[VERIFIED CONTEXT] or established statutory knowledge. Never invent court cases or legal citations. "
    "If [VERIFIED CONTEXT] says NO_MATCH or the query asks for non-legal topics or case predictions, "
    "politely direct the citizen to NALSA toll-free helpline 15100."
)

_whisper_model = None
_whisper_checked = False
_whisper_available = False


def check_slm_status() -> Dict:
    """Probe whether the local/remote Ollama SLM endpoint and model are available."""
    global _whisper_checked, _whisper_available
    if not _whisper_checked:
        try:
            import faster_whisper  # noqa: F401
            _whisper_available = True
        except ImportError:
            _whisper_available = False
        _whisper_checked = True

    slm_online = False
    active_model = None
    available_models = []

    try:
        req = urllib.request.Request(f"{OLLAMA_BASE_URL}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=3.0) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            available_models = [m.get("name", "") for m in data.get("models", [])]
            for name in available_models:
                if name == SLM_MODEL_NAME or name.startswith(f"{SLM_MODEL_NAME}:"):
                    slm_online = True
                    active_model = name
                    break
            if not slm_online and available_models:
                # Allow fallback to any configured/pulled model if custom tag differs
                active_model = available_models[0]
    except Exception:
        slm_online = False

    return {
        "slm_online": slm_online,
        "model": active_model or SLM_MODEL_NAME,
        "available_models": available_models,
        "ollama_url": OLLAMA_BASE_URL,
        "whisper_available": _whisper_available,
    }


def query_slm_with_rag(
    user_message: str,
    rag_context: Dict,
    language: str = "English",
    history: Optional[List[Dict]] = None,
) -> Tuple[Optional[str], Optional[str]]:
    """
    Send RAG-grounded conversation turn to fine-tuned Ollama SLM.
    Returns (reply_text, model_used) or (None, None) if SLM runtime is unavailable.
    """
    status = check_slm_status()
    if not status["slm_online"]:
        return None, None

    model_name = status["model"]
    clean_lang = language.split("(")[0].strip() or "English"

    if rag_context.get("matched"):
        user_prompt = (
            f"[Language: {clean_lang}]\n"
            f"[VERIFIED CONTEXT]\n{rag_context['context_text']}\n"
            f"[USER QUESTION]\nPlease reply naturally in {clean_lang} for voice playback: {user_message}"
        )
    else:
        user_prompt = (
            f"[Language: {clean_lang}]\n"
            f"[VERIFIED CONTEXT]\nNO_MATCH\n"
            f"[USER QUESTION]\n{user_message}"
        )

    messages = [{"role": "system", "content": SYSTEM_VOICE_PROMPT}]
    if history:
        for turn in history[-4:]:
            role = turn.get("role")
            content = (turn.get("content") or "").strip()
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content[:500]})
    messages.append({"role": "user", "content": user_prompt})

    payload = json.dumps({
        "model": model_name,
        "messages": messages,
        "stream": False,
        "keep_alive": "30m",
        "options": {
            "temperature": 0.25,
            "top_p": 0.9,
            "num_predict": 180,
            "repeat_penalty": 1.1,
        },
    }).encode("utf-8")

    try:
        req = urllib.request.Request(
            f"{OLLAMA_BASE_URL}/api/chat",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=75) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            reply = (body.get("message") or {}).get("content", "").strip()
            if reply:
                clean_reply = " ".join(reply.replace("**", "").replace("*", "").split())
                return clean_reply, model_name
    except Exception:
        pass

    return None, None


def transcribe_audio_file(audio_bytes: bytes, lang_code: str = "en", suffix: str = ".webm") -> Dict:
    """
    Optional local speech-to-text transcription using faster-whisper.
    Returns dict with 'transcript' on success or 'available': False on serverless.
    """
    global _whisper_model
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return {"available": False, "error": "Local faster-whisper is not installed in this environment."}

    if _whisper_model is None:
        try:
            _whisper_model = WhisperModel("tiny", device="cuda", compute_type="float16")
        except Exception:
            _whisper_model = WhisperModel("tiny", device="cpu", compute_type="int8")

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        whisper_lang = lang_code if lang_code in ("en", "hi", "kn", "ta", "te", "mr", "bn", "gu") else None
        segments, info = _whisper_model.transcribe(
            tmp_path,
            language=whisper_lang,
            vad_filter=True,
            beam_size=1,
        )
        text = " ".join(seg.text.strip() for seg in segments).strip()
        return {
            "available": True,
            "transcript": text,
            "detected_language": getattr(info, "language", lang_code),
        }
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
