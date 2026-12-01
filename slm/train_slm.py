"""
Local 4-bit QLoRA Fine-Tuning Script for Adhikar Saathi SLM
Hardware target: NVIDIA GeForce RTX 4050 Laptop GPU (6 GB VRAM) + Windows Python 3.11
Base Model: Qwen/Qwen2.5-1.5B-Instruct
"""

import argparse
import gc
import json
import os
import time
import torch
from datasets import load_dataset
from peft import LoraConfig, PeftModel, prepare_model_for_kbit_training
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from trl import SFTConfig, SFTTrainer

SLM_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
TRAIN_PATH = os.path.join(SLM_DIR, "dataset", "train.jsonl")
VAL_PATH = os.path.join(SLM_DIR, "dataset", "val.jsonl")
ADAPTER_DIR = os.path.join(SLM_DIR, "checkpoints", "adhikar_lora_adapter")
CHECKPOINT_DIR = os.path.join(SLM_DIR, "checkpoints", "runs")
MERGED_DIR = os.path.join(SLM_DIR, "merged_model")
METRICS_PATH = os.path.join(SLM_DIR, "checkpoints", "training_metrics.json")


def format_chat_examples(examples, tokenizer):
    texts = []
    for msgs in examples["messages"]:
        txt = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=False)
        texts.append(txt)
    return {"text": texts}


def train_and_merge(model_id: str = DEFAULT_MODEL_ID, epochs: int = 3, max_length: int = 512, skip_train: bool = False):
    os.makedirs(ADAPTER_DIR, exist_ok=True)
    os.makedirs(CHECKPOINT_DIR, exist_ok=True)
    os.makedirs(MERGED_DIR, exist_ok=True)

    print(f"Loading tokenizer for {model_id}...")
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=False)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    metrics_summary = {"model_id": model_id, "epochs": epochs, "max_length": max_length}

    if not skip_train:
        if not torch.cuda.is_available():
            raise RuntimeError("CUDA GPU not detected. Local RTX 4050 CUDA PyTorch is required.")

        print(f"GPU: {torch.cuda.get_device_name(0)} | VRAM: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
        raw_ds = load_dataset("json", data_files={"train": TRAIN_PATH, "validation": VAL_PATH})
        train_ds = raw_ds["train"].map(
            lambda batch: format_chat_examples(batch, tokenizer),
            batched=True,
            remove_columns=raw_ds["train"].column_names,
        )
        val_ds = raw_ds["validation"].map(
            lambda batch: format_chat_examples(batch, tokenizer),
            batched=True,
            remove_columns=raw_ds["validation"].column_names,
        )
        print(f"Prepared {len(train_ds)} train samples and {len(val_ds)} val samples.")

        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )

        print("Loading base model in 4-bit NF4 for QLoRA...")
        model = AutoModelForCausalLM.from_pretrained(
            model_id,
            quantization_config=bnb_config,
            device_map="auto",
            torch_dtype=torch.bfloat16,
        )
        model.config.use_cache = False
        model = prepare_model_for_kbit_training(model)

        lora_config = LoraConfig(
            r=16,
            lora_alpha=32,
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM",
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
        )

        sft_args = SFTConfig(
            output_dir=CHECKPOINT_DIR,
            num_train_epochs=epochs,
            per_device_train_batch_size=1,
            per_device_eval_batch_size=1,
            gradient_accumulation_steps=8,
            learning_rate=2e-4,
            lr_scheduler_type="cosine",
            warmup_steps=10,
            max_length=max_length,
            dataset_text_field="text",
            packing=False,
            optim="paged_adamw_8bit",
            bf16=True,
            fp16=False,
            gradient_checkpointing=True,
            gradient_checkpointing_kwargs={"use_reentrant": False},
            eval_strategy="steps",
            eval_steps=40,
            save_strategy="steps",
            save_steps=80,
            save_total_limit=2,
            logging_steps=10,
            dataloader_num_workers=0,
            dataloader_pin_memory=False,
            report_to="none",
        )

        trainer = SFTTrainer(
            model=model,
            args=sft_args,
            train_dataset=train_ds,
            eval_dataset=val_ds,
            processing_class=tokenizer,
            peft_config=lora_config,
        )

        trainer.model.print_trainable_parameters()
        t0 = time.time()
        print("Starting QLoRA fine-tuning...")
        train_result = trainer.train()
        elapsed = time.time() - t0
        eval_result = trainer.evaluate()

        print(f"Training completed in {elapsed:.1f}s | Train loss: {train_result.training_loss:.4f} | Eval loss: {eval_result.get('eval_loss', -1):.4f}")
        metrics_summary.update({
            "train_samples": len(train_ds),
            "val_samples": len(val_ds),
            "elapsed_seconds": round(elapsed, 2),
            "train_loss": round(float(train_result.training_loss), 4),
            "eval_loss": round(float(eval_result.get("eval_loss", -1)), 4),
            "peak_vram_gb": round(torch.cuda.max_memory_allocated() / 1e9, 3),
        })

        with open(METRICS_PATH, "w", encoding="utf-8") as f:
            json.dump(metrics_summary, f, indent=2)

        trainer.model.save_pretrained(ADAPTER_DIR)
        tokenizer.save_pretrained(ADAPTER_DIR)
        print(f"Saved LoRA adapter to {ADAPTER_DIR}")

        # Release VRAM cleanly before lossless CPU merge
        del trainer, model
        gc.collect()
        torch.cuda.empty_cache()

    print("Merging LoRA adapter with base model in full bf16 precision on CPU (lossless export)...")
    base_cpu = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.bfloat16,
        device_map={"": "cpu"},
        low_cpu_mem_usage=True,
    )
    peft_model = PeftModel.from_pretrained(base_cpu, ADAPTER_DIR, device_map={"": "cpu"})
    merged_model = peft_model.merge_and_unload()
    merged_model.save_pretrained(MERGED_DIR, safe_serialization=True)
    tokenizer.save_pretrained(MERGED_DIR)
    print(f"Merged safetensors model saved cleanly to {MERGED_DIR}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fine-tune Adhikar Saathi Qwen2.5-1.5B SLM")
    parser.add_argument("--model", default=DEFAULT_MODEL_ID)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--max-length", type=int, default=512)
    parser.add_argument("--skip-train", action="store_true")
    args = parser.parse_args()
    train_and_merge(args.model, args.epochs, args.max_length, args.skip_train)
