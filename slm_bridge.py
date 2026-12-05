"""
SLM & Gemini Voice-to-Voice Bridge for Adhikar Saathi.
Integrates:
1. Locally fine-tuned Qwen2.5-1.5B-Instruct (via Ollama) for statutory queries & voice turns
2. Single Google Gemini API integration (GEMINI_API_KEY) for STT, Neural WAV TTS, and serverless LLM fallback
3. Local faster-whisper STT fallback (with zero serverless import failures on Vercel)
"""

import base64
import importlib.util
import io
import json
import os
import struct
import tempfile
import urllib.error
import urllib.request
import wave
from typing import Dict, List, Optional, Tuple

OLLAMA_BASE_URL = os.environ.get("ADHIKAR_SLM_URL", "http://127.0.0.1:11434").rstrip("/")
SLM_MODEL_NAME = os.environ.get("ADHIKAR_SLM_MODEL", "adhikar-saathi")

SYSTEM_VOICE_PROMPT = (
    "You are Adhikar Saathi (\"Know your rights. Find your next step.\"), a pan-India "
    "citizen legal literacy and statutory guidance voice assistant. Respond warmly, clearly, "
    "and concisely in plain spoken language suitable for voice playback (under 4 short sentences). "
    "Cite only verified Indian statutes, sections, and official helplines from the provided "
    "[VERIFIED CONTEXT] or established statutory law (Constitution of India, BNS/BNSS/BSA, IT Act, NALSA). "
    "Never invent court cases or fake citations. If [VERIFIED CONTEXT] says NO_MATCH or the query asks for "
    "non-legal topics (weather, fiction, spaceships, fake cases) or outcome predictions, politely refuse "
    "and direct the citizen to NALSA 24x7 toll-free helpline 15100."
)

SYSTEM_QUERY_PROMPT = (
    "You are Adhikar Saathi, an Indian citizen statutory guidance AI. Answer the citizen's legal inquiry "
    "in crisp, plain, empathetic language (3 to 5 clear sentences) directly tailored to their exact situation, "
    "grounded in the supplied [VERIFIED CONTEXT] and verified Indian statutory acts. Include concrete statutory "
    "basis and immediate next action or helpline (15100 / 112 / 1930 / 181 as appropriate). Never fabricate case law."
)

_whisper_model = None
_whisper_checked = False
_whisper_available = False


def _load_local_dotenv() -> None:
    """Populate environment variables from a local .env file if present (zero external deps)."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if not os.path.isfile(env_path):
        return
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k = k.strip()
                v = v.strip().strip('"').strip("'")
                if k and k not in os.environ:
                    os.environ[k] = v
    except OSError:
        pass


_load_local_dotenv()


def _get_gemini_api_key() -> str:
    """Resolve the single configured Gemini API key from environment variables."""
    _load_local_dotenv()
    return (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").strip()


def check_slm_status() -> Dict:
    """Probe local Ollama SLM, faster-whisper STT, and Gemini Voice API readiness quickly."""
    global _whisper_checked, _whisper_available
    if not _whisper_checked:
        try:
            _whisper_available = importlib.util.find_spec("faster_whisper") is not None
        except Exception:
            _whisper_available = False
        _whisper_checked = True

    slm_online = False
    active_model = None
    available_models: List[str] = []

    try:
        req = urllib.request.Request(f"{OLLAMA_BASE_URL}/api/tags", method="GET")
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            available_models = [m.get("name", "") for m in data.get("models", [])]
            for name in available_models:
                if name == SLM_MODEL_NAME or name.startswith(f"{SLM_MODEL_NAME}:"):
                    slm_online = True
                    active_model = name
                    break
            if not slm_online and available_models:
                active_model = available_models[0]
    except Exception:
        slm_online = False

    gemini_ready = bool(_get_gemini_api_key())
    return {
        "slm_online": slm_online,
        "model": active_model or SLM_MODEL_NAME,
        "available_models": available_models,
        "ollama_url": OLLAMA_BASE_URL,
        "whisper_available": _whisper_available,
        "api_voice_ready": gemini_ready,
        "api_provider": "gemini" if gemini_ready else None,
        "tts_api_ready": gemini_ready,
    }


def _call_ollama_chat(
    messages: List[Dict],
    model_name: str,
    num_predict: int = 200,
) -> Optional[str]:
    """Invoke local Ollama SLM chat endpoint cleanly."""
    payload = json.dumps({
        "model": model_name,
        "messages": messages,
        "stream": False,
        "keep_alive": "30m",
        "options": {
            "temperature": 0.25,
            "top_p": 0.9,
            "num_predict": num_predict,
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
                return " ".join(reply.replace("**", "").replace("*", "").split())
    except Exception:
        pass
    return None


def _call_gemini_llm(
    messages: List[Dict],
    api_key: str,
    max_tokens: int = 260,
) -> Tuple[Optional[str], Optional[str]]:
    """Call Google Gemini 2.5 Flash using Python stdlib as serverless/fallback runtime."""
    if not api_key:
        return None, None

    try:
        sys_text = ""
        contents = []
        for m in messages:
            role = m.get("role")
            content = m.get("content", "")
            if role == "system":
                sys_text = content
            elif role == "assistant":
                contents.append({"role": "model", "parts": [{"text": content}]})
            else:
                contents.append({"role": "user", "parts": [{"text": content}]})

        body_obj = {
            "contents": contents,
            "generationConfig": {
                "temperature": 0.25,
                "maxOutputTokens": max_tokens,
                "thinkingConfig": {"thinkingBudget": 0},
            },
        }
        if sys_text:
            body_obj["systemInstruction"] = {"parts": [{"text": sys_text}]}

        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        req = urllib.request.Request(
            url,
            data=json.dumps(body_obj).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        parts = data["candidates"][0]["content"]["parts"]
        text = " ".join(p.get("text", "") for p in parts).strip()
        if text:
            return " ".join(text.replace("**", "").replace("*", "").split()), "api:gemini-2.5-flash"
    except Exception:
        pass

    return None, None


def query_slm_with_rag(
    user_message: str,
    rag_context: Dict,
    language: str = "English",
    history: Optional[List[Dict]] = None,
    mode: str = "voice",
) -> Tuple[Optional[str], Optional[str]]:
    """
    Hybrid statutory inference router:
    - Verified RAG match -> locally fine-tuned Adhikar Saathi SLM (Ollama) first, with Gemini fallback
    - General civic-legal queries, greetings, or multi-turn follow-ups -> Gemini 2.5 Flash first (zero 1.5B hallucination), with Ollama fallback
    - Out-of-scope queries -> strict NO_MATCH anti-hallucination refusal -> NALSA 15100
    """
    status = check_slm_status()
    gemini_key = _get_gemini_api_key()
    clean_lang = language.split("(")[0].strip() or "English"
    is_matched_rag = bool(rag_context.get("matched"))
    is_conversational = bool(rag_context.get("conversational") or rag_context.get("general_legal"))

    if is_matched_rag:
        user_prompt = (
            f"[Language: {clean_lang}]\n"
            f"[VERIFIED CONTEXT]\n{rag_context['context_text']}\n"
            f"[USER QUESTION]\nAnswer directly and helpfully in {clean_lang} using the facts above "
            f"(do NOT start with 'This is FALSE' unless the user specifically asked a true/false question): {user_message}"
        )
    elif is_conversational:
        user_prompt = (
            f"[Language: {clean_lang}]\n"
            f"[CONTEXT]\nGeneral Indian Constitutional & Statutory Legal Aid Assistant (use only verified Acts: Constitution, BNS/BNSS/BSA, PWDVA, IT Act, Consumer Protection Act, Prevention of Corruption Act, Labour Codes, NALSA 15100; do not invent helpline numbers or fake case citations). "
            f"If the user greets or asks a follow-up referring to earlier conversation turns, answer naturally in context.\n"
            f"[USER QUESTION]\nPlease respond helpfully in {clean_lang}: {user_message}"
        )
    else:
        user_prompt = (
            f"[Language: {clean_lang}]\n"
            f"[VERIFIED CONTEXT]\nNO_MATCH\n"
            f"[USER QUESTION]\n{user_message}"
        )

    sys_prompt = SYSTEM_QUERY_PROMPT if mode == "consultation" else SYSTEM_VOICE_PROMPT
    messages = [{"role": "system", "content": sys_prompt}]
    if history:
        for turn in history[-6:]:
            role = turn.get("role")
            content = (turn.get("content") or "").strip()
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content[:500]})
    messages.append({"role": "user", "content": user_prompt})

    # Prefer Gemini 2.5 Flash for ungrounded general legal topics / follow-ups / greetings so 1.5B never hallucinates
    if not is_matched_rag and is_conversational and gemini_key:
        reply, eng = _call_gemini_llm(
            messages=messages,
            api_key=gemini_key,
            max_tokens=300 if mode == "consultation" else 220,
        )
        if reply:
            return reply, eng

    if status["slm_online"]:
        reply = _call_ollama_chat(
            messages=messages,
            model_name=status["model"],
            num_predict=240 if mode == "consultation" else 180,
        )
        if reply:
            return reply, f"slm:{status['model']}"

    if gemini_key:
        return _call_gemini_llm(
            messages=messages,
            api_key=gemini_key,
            max_tokens=280 if mode == "consultation" else 200,
        )

    return None, None


def _transcribe_with_gemini(
    audio_bytes: bytes,
    lang_code: str,
    mime_type: str,
    api_key: str,
) -> Optional[Dict]:
    """Transcribe browser audio bytes using Google Gemini 2.5 Flash."""
    lang_names = {
        "en": "English", "hi": "Hindi", "kn": "Kannada", "ta": "Tamil",
        "te": "Telugu", "mr": "Marathi", "bn": "Bengali", "gu": "Gujarati",
    }
    target_lang = lang_names.get(lang_code, "English")

    try:
        clean_mime = (mime_type or "audio/webm").split(";")[0].strip()
        if clean_mime not in ("audio/wav", "audio/webm", "audio/ogg", "audio/mp3", "audio/mpeg", "audio/mp4", "audio/aac"):
            clean_mime = "audio/webm"
        b64_audio = base64.b64encode(audio_bytes).decode("ascii")
        payload = json.dumps({
            "contents": [{
                "parts": [
                    {
                        "text": (
                            f"Listen carefully to this spoken citizen audio (expected language: {target_lang}, or English). "
                            "Transcribe ONLY clearly spoken words accurately. Do NOT translate or answer the question. "
                            "If there is only silence, clicks, or unintelligible background noise, reply strictly with: [NO_SPEECH]"
                        )
                    },
                    {"inlineData": {"mimeType": clean_mime, "data": b64_audio}},
                ]
            }],
            "generationConfig": {
                "temperature": 0.0,
                "maxOutputTokens": 180,
                "thinkingConfig": {"thinkingBudget": 0},
            },
        }).encode("utf-8")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
        if "[NO_SPEECH]" in text or "EMPTY_AUDIO" in text:
            text = ""
        return {"available": True, "transcript": text, "detected_language": lang_code, "stt_provider": "gemini-2.5-flash"}
    except Exception:
        return None


def _is_silent_wav(audio_bytes: bytes) -> bool:
    """Detect pure-silence 16-bit PCM WAV buffers locally so cloud STT does not hallucinate."""
    if not audio_bytes.startswith(b"RIFF") or len(audio_bytes) < 64:
        return False
    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as wf:
            if wf.getsampwidth() != 2:
                return False
            frames = wf.readframes(wf.getnframes())
        if len(frames) < 2:
            return True
        samples = struct.unpack("<" + "h" * (len(frames) // 2), frames[: (len(frames) // 2) * 2])
        peak = max((abs(s) for s in samples), default=0)
        return peak < 250
    except Exception:
        return False


def transcribe_audio_file(
    audio_bytes: bytes,
    lang_code: str = "en",
    suffix: str = ".webm",
    mime_type: str = "audio/webm",
) -> Dict:
    """
    Transcribe speech using Gemini API first when GEMINI_API_KEY is configured,
    or fall back to local faster-whisper STT.
    """
    if not audio_bytes or _is_silent_wav(audio_bytes):
        return {"available": True, "transcript": "", "detected_language": lang_code, "stt_provider": "silence-guard"}

    gemini_key = _get_gemini_api_key()
    if gemini_key and audio_bytes:
        api_res = _transcribe_with_gemini(audio_bytes, lang_code, mime_type, gemini_key)
        if api_res is not None:
            return api_res

    global _whisper_model
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        if gemini_key:
            return {"available": True, "transcript": "", "error": "Gemini transcription request failed."}
        return {"available": False, "error": "Neither GEMINI_API_KEY nor local faster-whisper is active."}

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
            "stt_provider": "faster-whisper",
        }
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass


def _pcm_l16_to_wav_b64(pcm_bytes: bytes, sample_rate: int = 24000) -> str:
    """Wrap raw 16-bit mono PCM audio bytes into a standard browser-playable WAV container."""
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_bytes)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def synthesize_speech_audio(text: str, language: str = "English") -> Dict:
    """Generate natural spoken WAV voice audio via Google Gemini Flash Preview TTS."""
    clean_text = " ".join((text or "").split()).strip()
    if not clean_text:
        return {"available": False, "error": "Empty text"}

    spoken_text = clean_text[:520]
    gemini_key = _get_gemini_api_key()
    if not gemini_key:
        return {"available": False}

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={gemini_key}"
        payload = json.dumps({
            "contents": [{"parts": [{"text": spoken_text}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {
                    "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": "Kore"}}
                },
            },
        }).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=22) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        inline = data["candidates"][0]["content"]["parts"][0]["inlineData"]
        raw_b64 = inline.get("data", "")
        mime = inline.get("mimeType", "")
        raw_bytes = base64.b64decode(raw_b64)
        if "L16" in mime or "pcm" in mime.lower():
            rate = 24000
            for tok in mime.split(";"):
                if tok.strip().startswith("rate="):
                    try:
                        rate = int(tok.split("=", 1)[1])
                    except ValueError:
                        pass
            wav_b64 = _pcm_l16_to_wav_b64(raw_bytes, sample_rate=rate)
            return {"available": True, "audio_base64": wav_b64, "mime_type": "audio/wav", "tts_provider": "gemini-tts"}
        return {"available": True, "audio_base64": raw_b64, "mime_type": mime or "audio/wav", "tts_provider": "gemini-tts"}
    except Exception:
        return {"available": False}
