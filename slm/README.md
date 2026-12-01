# Adhikar Saathi Small Language Model (SLM) & Voice-to-Voice Pipeline

## Overview
Adhikar Saathi uses a **Hybrid RAG + Locally Fine-Tuned Small Language Model** architecture designed for **NVIDIA GeForce RTX 4050 (6 GB VRAM)** while remaining 100% compatible with serverless deployment on Vercel.

- **Base Model:** `Qwen/Qwen2.5-1.5B-Instruct`
- **Training Method:** 4-bit NF4 QLoRA (`r=16`, `lora_alpha=32`, `bf16`, `paged_adamw_8bit`, gradient checkpointing)
- **Dataset (`slm/dataset/`):** Curated from verified Indian Gazette statutory records (`data/rights_knowledge_base.json`), Myth-vs-Reality checks, 20 constitutional quiz scenarios, Pan-India DLSA offices, multilingual 8-language summaries, RAG-grounded prompts, and anti-hallucination safety refusals.
- **Serving Runtime:** Ollama (`adhikar-saathi` quantized model at `127.0.0.1:11434`) + Flask API (`/api/voice-chat`, `/api/slm-status`, `/api/stt`) + faster-whisper local Speech-to-Text fallback + browser Web Speech Voice-to-Voice interactive UI.

## Scripts

1. **Generate Dataset (`train.jsonl` & `val.jsonl`):**
   ```powershell
   python slm/build_dataset.py
   ```
2. **Train QLoRA & Merge Lossless BF16 Weights Locally:**
   ```powershell
   .\.venv-slm\Scripts\python.exe slm\train_slm.py --epochs 3 --max-length 512
   ```
3. **Convert Merged Weights to Q8_0 GGUF & Register inside Ollama:**
   ```powershell
   # Clone llama.cpp converter (sparse) and export Q8_0 GGUF
   python <llama.cpp>/convert_hf_to_gguf.py slm\merged_model --outfile slm\adhikar-saathi-q8_0.gguf --outtype q8_0
   ollama create adhikar-saathi -f slm\Modelfile
   ```
4. **Launch Hybrid Voice-to-Voice + Local SLM Server:**
   ```powershell
   .\run_slm_app.bat
   ```
