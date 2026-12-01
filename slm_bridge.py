"""
SLM & Voice-to-Voice Bridge for Adhikar Saathi.
Integrates:
1. Locally fine-tuned Qwen2.5-1.5B-Instruct (via Ollama) for statutory queries & voice turns
2. Optional Voice/Chat API Key runtime (Gemini 2.5 Flash + Flash Preview TTS, Groq, OpenAI)
3. Local faster-whisper STT fallback (with zero serverless import failures on Vercel)
"""

import base64
import io
import json
import os
import tempfile
import urllib.error
import urllib.request
import uuid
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


def _detect_provider(api_key: str, requested_provider: Optional[str] = None) -> str:
    """Resolve provider name from explicit preference or key prefix."""
    req = (requested_provider or "").strip().lower()
    if req in ("gemini", "google", "groq", "openai"):
        return "gemini" if req == "google" else req
    if api_key.startswith("AIza"):
        return "gemini"
    if api_key.startswith("gsk_"):
        return "groq"
    if api_key.startswith("sk-"):
        return "openai"
    return "gemini"


def _resolve_api_config(
    custom_api_key: Optional[str] = None,
    custom_provider: Optional[str] = None,
) -> Dict:
    """Resolve active external Voice/LLM API key without exposing secret strings."""
    cleaned = (custom_api_key or "").strip()
    if cleaned:
        return {
            "configured": True,
            "api_key": cleaned,
            "provider": _detect_provider(cleaned, custom_provider),
            "source": "custom",
        }

    req = (custom_provider or "").strip().lower()
    env_candidates = [
        ("gemini", os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""),
        ("groq", os.environ.get("GROQ_API_KEY") or ""),
        ("openai", os.environ.get("OPENAI_API_KEY") or ""),
    ]
    if req in ("gemini", "google", "groq", "openai"):
        norm_req = "gemini" if req == "google" else req
        env_candidates.sort(key=lambda item: 0 if item[0] == norm_req else 1)

    for prov, val in env_candidates:
        val = val.strip()
        if val:
            return {
                "configured": True,
                "api_key": val,
                "provider": prov,
                "source": "server_env",
            }

    return {"configured": False, "api_key": "", "provider": None, "source": None}


def check_slm_status(
    custom_api_key: Optional[str] = None,
    custom_provider: Optional[str] = None,
) -> Dict:
    """Probe Ollama SLM, faster-whisper STT, and Voice API key availability."""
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

    api_cfg = _resolve_api_config(custom_api_key, custom_provider)
    return {
        "slm_online": slm_online,
        "model": active_model or SLM_MODEL_NAME,
        "available_models": available_models,
        "ollama_url": OLLAMA_BASE_URL,
        "whisper_available": _whisper_available,
        "api_voice_ready": api_cfg["configured"],
        "api_provider": api_cfg["provider"],
        "api_source": api_cfg["source"],
        "tts_api_ready": api_cfg["configured"] and api_cfg["provider"] in ("gemini", "openai"),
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


def _call_external_llm(
    messages: List[Dict],
    api_cfg: Dict,
    max_tokens: int = 260,
) -> Tuple[Optional[str], Optional[str]]:
    """Call configured Gemini / Groq / OpenAI endpoint using Python stdlib."""
    if not api_cfg.get("configured"):
        return None, None

    provider = api_cfg["provider"]
    key = api_cfg["api_key"]

    try:
        if provider == "gemini":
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

            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}"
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

        elif provider in ("groq", "openai"):
            base = "https://api.groq.com/openai/v1" if provider == "groq" else "https://api.openai.com/v1"
            model = "llama-3.3-70b-versatile" if provider == "groq" else "gpt-4o-mini"
            req = urllib.request.Request(
                f"{base}/chat/completions",
                data=json.dumps({
                    "model": model,
                    "messages": messages,
                    "temperature": 0.25,
                    "max_tokens": max_tokens,
                }).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {key}",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["choices"][0]["message"]["content"].strip()
            if text:
                return " ".join(text.replace("**", "").replace("*", "").split()), f"api:{model}"
    except Exception:
        pass

    return None, None


def query_slm_with_rag(
    user_message: str,
    rag_context: Dict,
    language: str = "English",
    history: Optional[List[Dict]] = None,
    api_key: Optional[str] = None,
    provider: Optional[str] = None,
    mode: str = "voice",
) -> Tuple[Optional[str], Optional[str]]:
    """
    Send RAG-grounded conversation turn to fine-tuned Ollama SLM first,
    automatically failing over to configured API key (Gemini/Groq/OpenAI) when serverless.
    """
    status = check_slm_status(custom_api_key=api_key, custom_provider=provider)
    clean_lang = language.split("(")[0].strip() or "English"

    if rag_context.get("matched"):
        user_prompt = (
            f"[Language: {clean_lang}]\n"
            f"[VERIFIED CONTEXT]\n{rag_context['context_text']}\n"
            f"[USER QUESTION]\nPlease answer naturally in {clean_lang}: {user_message}"
        )
    elif rag_context.get("general_legal"):
        user_prompt = (
            f"[Language: {clean_lang}]\n"
            f"[VERIFIED CONTEXT]\nGENERAL_INDIAN_STATUTORY_GUIDANCE (Use verified Constitution/BNS/BNSS/Labour/Consumer Acts & NALSA 15100; do not invent case citations)\n"
            f"[USER QUESTION]\nPlease answer practically in {clean_lang}: {user_message}"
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
        for turn in history[-4:]:
            role = turn.get("role")
            content = (turn.get("content") or "").strip()
            if role in ("user", "assistant") and content:
                messages.append({"role": role, "content": content[:500]})
    messages.append({"role": "user", "content": user_prompt})

    if status["slm_online"]:
        reply = _call_ollama_chat(
            messages=messages,
            model_name=status["model"],
            num_predict=240 if mode == "consultation" else 180,
        )
        if reply:
            return reply, f"slm:{status['model']}"

    api_cfg = _resolve_api_config(api_key, provider)
    if api_cfg["configured"]:
        return _call_external_llm(
            messages=messages,
            api_cfg=api_cfg,
            max_tokens=280 if mode == "consultation" else 200,
        )

    return None, None


def _encode_multipart_audio(field_map: Dict[str, str], filename: str, audio_bytes: bytes, mime_type: str) -> Tuple[bytes, str]:
    """Encode multipart/form-data body using Python stdlib for OpenAI/Groq Whisper."""
    boundary = uuid.uuid4().hex
    parts: List[bytes] = []
    for k, v in field_map.items():
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8")
        )
    parts.append(
        (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{filename}\"\r\n"
            f"Content-Type: {mime_type}\r\n\r\n"
        ).encode("utf-8")
        + audio_bytes
        + f"\r\n--{boundary}--\r\n".encode("utf-8")
    )
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def _transcribe_with_api(
    audio_bytes: bytes,
    lang_code: str,
    mime_type: str,
    filename: str,
    api_cfg: Dict,
) -> Optional[Dict]:
    """Transcribe browser audio bytes using Gemini 2.5 Flash or Groq/OpenAI Whisper."""
    provider = api_cfg["provider"]
    key = api_cfg["api_key"]
    lang_names = {
        "en": "English", "hi": "Hindi", "kn": "Kannada", "ta": "Tamil",
        "te": "Telugu", "mr": "Marathi", "bn": "Bengali", "gu": "Gujarati",
    }
    target_lang = lang_names.get(lang_code, "English")

    try:
        if provider == "gemini":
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
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={key}"
            req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            if "[NO_SPEECH]" in text or "EMPTY_AUDIO" in text:
                text = ""
            return {"available": True, "transcript": text, "detected_language": lang_code, "stt_provider": "gemini-2.5-flash"}

        elif provider in ("groq", "openai"):
            base = "https://api.groq.com/openai/v1" if provider == "groq" else "https://api.openai.com/v1"
            model = "whisper-large-v3-turbo" if provider == "groq" else "whisper-1"
            body, content_type = _encode_multipart_audio(
                {"model": model, "language": lang_code if lang_code in lang_names else "en"},
                filename or "voice.webm",
                audio_bytes,
                (mime_type or "audio/webm").split(";")[0].strip(),
            )
            req = urllib.request.Request(
                f"{base}/audio/transcriptions",
                data=body,
                headers={"Content-Type": content_type, "Authorization": f"Bearer {key}"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            return {"available": True, "transcript": (data.get("text") or "").strip(), "detected_language": lang_code, "stt_provider": f"{provider}:{model}"}
    except Exception:
        pass
    return None


def transcribe_audio_file(
    audio_bytes: bytes,
    lang_code: str = "en",
    suffix: str = ".webm",
    mime_type: str = "audio/webm",
    api_key: Optional[str] = None,
    provider: Optional[str] = None,
) -> Dict:
    """
    Transcribe speech using API Key (Gemini/Groq/OpenAI) first when configured,
    or fall back to local faster-whisper STT.
    """
    api_cfg = _resolve_api_config(api_key, provider)
    if api_cfg["configured"] and audio_bytes:
        api_res = _transcribe_with_api(audio_bytes, lang_code, mime_type, f"voice{suffix}", api_cfg)
        if api_res is not None:
            return api_res

    global _whisper_model
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        if api_cfg["configured"]:
            return {"available": True, "transcript": "", "error": "Audio transcription API request failed."}
        return {"available": False, "error": "Neither Voice API Key nor local faster-whisper is active."}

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


def synthesize_speech_audio(
    text: str,
    language: str = "English",
    api_key: Optional[str] = None,
    provider: Optional[str] = None,
) -> Dict:
    """
    Generate natural spoken voice audio via Gemini Flash TTS or OpenAI TTS.
    Returns {'available': True, 'audio_base64': ..., 'mime_type': 'audio/wav'} on success.
    """
    clean_text = " ".join((text or "").split()).strip()
    if not clean_text:
        return {"available": False, "error": "Empty text"}

    spoken_text = clean_text[:520]
    api_cfg = _resolve_api_config(api_key, provider)
    if not api_cfg["configured"]:
        return {"available": False}

    prov = api_cfg["provider"]
    key = api_cfg["api_key"]

    try:
        if prov == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={key}"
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

        elif prov == "openai":
            req = urllib.request.Request(
                "https://api.openai.com/v1/audio/speech",
                data=json.dumps({
                    "model": "tts-1",
                    "voice": "nova",
                    "input": spoken_text,
                    "response_format": "mp3",
                }).encode("utf-8"),
                headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=22) as resp:
                mp3_bytes = resp.read()
            return {
                "available": True,
                "audio_base64": base64.b64encode(mp3_bytes).decode("ascii"),
                "mime_type": "audio/mpeg",
                "tts_provider": "openai-tts",
            }
    except Exception:
        pass

    return {"available": False}
