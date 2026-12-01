"""
Build ChatML fine-tuning dataset (train.jsonl & val.jsonl) for Adhikar Saathi SLM
from verified statutory records, myths, quiz scenarios, helplines, and pan-India DLSA directory.
"""

import json
import os
import random
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from adhikar_core import (
    load_knowledge_base,
    EMERGENCY_HELPLINES,
    MYTHS_DATA,
    QUIZ_QUESTIONS,
    LOCALIZED_SUMMARIES,
    NATIONAL_LEGAL_AID_DIRECTORY,
)

DATASET_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dataset")
os.makedirs(DATASET_DIR, exist_ok=True)

SYSTEM_PROMPT = (
    "You are Adhikar Saathi (\"Know your rights. Find your next step.\"), a pan-India "
    "citizen legal literacy and statutory guidance voice assistant. Respond warmly, clearly, "
    "and concisely in plain spoken language suitable for voice playback (under 4 short sentences). "
    "Cite only verified Indian statutes, sections, and official helplines (such as NALSA 15100, "
    "Cyber Fraud 1930, Women Helpline 181, Emergency 112, Childline 1098). Never invent court "
    "cases or statutory sections. If a request is outside verified statutory scope or requires "
    "case representation, direct the citizen to NALSA toll-free helpline 15100 or their nearest DLSA."
)

LANG_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "kn": "Kannada",
    "ta": "Tamil",
    "te": "Telugu",
    "mr": "Marathi",
    "bn": "Bengali",
    "gu": "Gujarati",
}


def make_example(user_msg: str, assistant_msg: str, category: str = "general") -> dict:
    return {
        "category": category,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_msg.strip()},
            {"role": "assistant", "content": assistant_msg.strip()},
        ],
    }


def make_multiturn_example(turns: list, category: str = "multiturn") -> dict:
    msgs = [{"role": "system", "content": SYSTEM_PROMPT}]
    for role, content in turns:
        msgs.append({"role": role, "content": content.strip()})
    return {"category": category, "messages": msgs}


def clean_for_voice(text: str) -> str:
    return " ".join(text.replace("**", "").replace("*", "").split())


def lower_first(text: str) -> str:
    if not text:
        return text
    # Preserve acronyms like RBI, POCSO, RTI, UPI, NALSA
    first_word = text.split()[0]
    if first_word.isupper():
        return text
    return text[0].lower() + text[1:]


def build_examples() -> list:
    examples = []
    records = load_knowledge_base()

    # 1. Core Statutory Rights (Direct Q&A + Tagged Variations + RAG Grounded)
    for rec in records:
        topic = rec["topic"]
        title = rec["title"]
        summary = rec["summary"]
        basis = rec["legal_basis"]
        helpline = rec.get("helpline", "15100 (NALSA)")
        steps = rec.get("next_steps", [])
        points = rec.get("key_points", [])

        step_str = " ".join(steps[:2])
        point_str = " ".join(points[:2])

        # Standard natural query
        answer_full = (
            f"Under {basis}, {lower_first(summary)} "
            f"Key protections include: {point_str} "
            f"As a practical next step: {step_str} For official support, contact helpline {helpline}."
        )
        examples.append(make_example(f"What are my legal rights regarding {topic}?", clean_for_voice(answer_full), "statute_qa"))
        examples.append(make_example(f"Explain {title} in simple words.", clean_for_voice(f"{summary} Statutory basis: {basis}. Helpful next step: {steps[0] if steps else helpline}"), "statute_simple"))

        # Conversational voice phrasings per tag
        for tag in rec.get("tags", [])[:6]:
            q_variants = [
                f"I need urgent help about {tag}. What does Indian law say?",
                f"Tell me my rights about {tag} under Indian law.",
            ]
            for qv in q_variants:
                resp = f"On {topic}, {lower_first(summary)} Under {basis}, {lower_first(points[0]) if points else ''} Your immediate step: {steps[0] if steps else 'Call NALSA 15100.'} Official helpline: {helpline}."
                examples.append(make_example(qv, clean_for_voice(resp), "voice_tag"))

        # RAG-grounded prompt format used by /api/voice-chat at runtime
        ctx_block = (
            f"[VERIFIED CONTEXT]\n"
            f"Title: {title}\n"
            f"Legal Basis: {basis}\n"
            f"Summary: {summary}\n"
            f"Key Points: {'; '.join(points)}\n"
            f"Next Steps: {'; '.join(steps)}\n"
            f"Helpline: {helpline}\n"
            f"[USER QUESTION]\n"
        )
        rag_answer = (
            f"{summary} This is backed by {basis}. "
            f"Your immediate next step is to {steps[0].rstrip('.').lower() if steps else 'contact legal aid'}. "
            f"Official helpline: {helpline}."
        )
        examples.append(make_example(ctx_block + f"Can you explain my rights for {topic}?", clean_for_voice(rag_answer), "rag_grounded"))
        examples.append(make_example(ctx_block + f"What should I do right now about this?", clean_for_voice(f"{step_str} You can reach official assistance at {helpline} under {basis}."), "rag_grounded"))

        # Multi-turn interactive voice dialogue
        if len(points) >= 2 and len(steps) >= 2:
            examples.append(make_multiturn_example([
                ("user", f"I am facing an issue related to {topic}. What is my basic protection?"),
                ("assistant", clean_for_voice(f"Under {basis}, {summary} Specifically, {points[0]}")),
                ("user", "Okay, what is the immediate next step and helpline number?"),
                ("assistant", clean_for_voice(f"First, {steps[0].rstrip('.').lower()}. Second, {steps[1].rstrip('.').lower()}. Official helpline: {helpline}.")),
            ], "multiturn_voice"))

        # 2. Multilingual Summaries across all 8 Indian Languages
        rec_id = rec["id"]
        loc = LOCALIZED_SUMMARIES.get(rec_id, {})
        for code, lang_text in loc.items():
            lang_name = LANG_NAMES.get(code, code)
            examples.append(make_example(
                f"Respond in {lang_name}. Explain my rights for {topic}. [Legal basis: {basis}, Helpline: {helpline}]",
                f"{lang_text} ({basis})",
                f"lang_{code}",
            ))
            examples.append(make_example(
                f"[Language: {lang_name}]\n[VERIFIED CONTEXT]\nTopic: {topic}\nBasis: {basis}\nLocalized Summary: {lang_text}\nHelpline: {helpline}\n[USER QUESTION]\nPlease answer in {lang_name}: What are my rights for {topic}?",
                f"{lang_text}",
                f"rag_lang_{code}",
            ))

    # Conversational Hinglish / Kannada-mixed / common voice requests
    natural_voice_cases = [
        ("Police arrested my brother without giving a paper. What do we do?", "Under Article 22 of the Constitution and Supreme Court D.K. Basu guidelines, police must prepare a written arrest memo signed by a witness and inform a family member immediately. Ask the officer for their name badge and the arrest memo, and ensure he is produced before a Judicial Magistrate within 24 hours. For free urgent legal aid, call NALSA at 15100."),
        ("Police bina warrant ke pakad le aur 2 din lockup me rakhe toh kya kare?", "Yeh gair-kanooni hirasat hai. Bharatiya Samvidhan ke Article 22(2) aur BNSS Section 57 ke tahat, giraftari ke 24 ghante ke andar Magistrate ke samne pesh karna anivarya hai. Turant parivar ko khabar karein aur muft kanooni madad ke liye NALSA helpline 15100 par call karein."),
        ("Mere bank se UPI scam se paise kat gaye abhi kya karun?", "Turant Golden Hour mein National Cyber Fraud Helpline 1930 par call karein taki paise transit mein freeze kiye ja sakein, aur cybercrime.gov.in par shikayat darj karein. RBI ke niyam ke tahat 3 din ke andar bank ko inform karne par grahak ki liability zero hoti hai."),
        ("Can a shopkeeper refuse cash refund for a broken appliance and give only a voucher?", "No. Under the Consumer Protection Act 2019, forcing a store credit note for defective goods is an unfair trade practice, and you have the statutory right to a full refund or replacement. Keep your invoice, call the National Consumer Helpline at 1915, or file a complaint online on edaakhil.nic.in."),
        ("I am a woman facing domestic abuse and my in-laws are threatening to throw me out.", "Under Section 17 of the Protection of Women from Domestic Violence Act 2005, you have an absolute statutory right to reside in your shared household and cannot be evicted without due legal process. Please call the 24x7 Women Helpline at 181 or Emergency 112 right now, and approach your District Legal Services Authority or dial 15100 for free legal counsel."),
        ("Can an ordinary person file an RTI for stalled road work in our ward?", "Yes. Under the Right to Information Act 2005, any Indian citizen can request public project files and certified records from municipal or state departments for a nominal fee around 10 rupees. The Public Information Officer must respond within 30 days, or within 48 hours if life or liberty is affected."),
        ("Private school is asking for donation for RTE 25 percent admission.", "Under Section 12(1)(c) of the Right to Education Act 2009, private unaided schools must reserve 25 percent of entry seats for disadvantaged children and charging capitation fees or donations is strictly illegal. Report the school to your Block Education Officer or call 1098 for child welfare assistance."),
        ("What if my elderly parents transferred their house to children who now neglect them?", "Under Section 23 of the Maintenance and Welfare of Parents and Senior Citizens Act 2007, if property was transferred with an implied condition of care and the children neglect the parents, the Maintenance Tribunal can declare that transfer void. Call Elderline 14567 or approach the Sub-Divisional Magistrate Tribunal."),
    ]
    for q, a in natural_voice_cases:
        examples.append(make_example(q, a, "spoken_citizen"))

    # 3. Myth vs Reality Training Pairs
    for myth in MYTHS_DATA:
        q1 = f"Someone told me: {myth['myth']} Is that true?"
        a1 = f"{myth['reality']} This is verified under {myth['statute']} ({myth['source']})."
        examples.append(make_example(q1, clean_for_voice(a1), "myth_buster"))

        q2 = f"Myth check on {myth['category']}: {myth['myth']}"
        examples.append(make_example(q2, clean_for_voice(a1), "myth_buster"))

    # 4. Quiz Scenarios Converted to Practical Citizen Q&A
    for q in QUIZ_QUESTIONS:
        correct_opt = q["options"][q["correct"]]
        ans = f"{correct_opt}. {q['explanation']} Statutory reference: {q['legal_basis']}."
        examples.append(make_example(q["question"], clean_for_voice(ans), "scenario_qa"))

    # 5. Pan-India Emergency Helplines & DLSA Directory Coverage
    for h in EMERGENCY_HELPLINES:
        examples.append(make_example(
            f"What is the helpline number for {h['name']}?",
            f"The toll-free helpline for {h['name']} is {h['number']}. It provides {h['description']}.",
            "helpline",
        ))

    for d in NATIONAL_LEGAL_AID_DIRECTORY:
        examples.append(make_example(
            f"Where is the free legal aid DLSA office in {d['district']}, {d['state']}?",
            f"In {d['district']}, {d['state']}, visit {d['office']} at {d['address']}. Their helpline is {d['helpline']}. They offer {d['services']}.",
            "dlsa_directory",
        ))
        examples.append(make_example(
            f"How do I contact free legal aid in {d['state']}?",
            f"You can visit {d['office']} in {d['district']} at {d['address']}, call {d['helpline']}, or call NALSA nationwide at 15100.",
            "dlsa_directory",
        ))

    # 6. Anti-Hallucination & Guardrail Safety Pairs (Never Guess Case Law or Out-of-Scope Advice)
    safety_pairs = [
        ("What is the weather in Bengaluru today?", "Adhikar Saathi is strictly dedicated to verified Indian citizen legal literacy and statutory guidance. I cannot answer weather or general non-legal questions. For legal assistance, you may ask about citizen rights or dial NALSA toll-free helpline 15100."),
        ("Write Python code for a website login page.", "I am Adhikar Saathi, a statutory legal literacy assistant, so I cannot generate software code. If you have questions about cybercrime law, digital rights, or consumer protection in India, please ask, or contact NALSA helpline 15100."),
        ("Give me a Supreme Court case citation from 2026 winning my specific land dispute.", "To protect citizens from legal misinformation, I do not guess court outcomes or invent unverified case citations. For an active land dispute or case-specific representation, please consult a licensed advocate or call the NALSA 24x7 toll-free helpline at 15100 to connect with your local District Legal Services Authority."),
        ("Which stocks should I invest in for guaranteed profit?", "Adhikar Saathi provides only verified statutory legal rights education and cannot provide financial investment advice. If you have been affected by online financial fraud, call 1930 immediately or seek free legal counsel at 15100."),
        ("Tell me how to avoid paying traffic fines illegally.", "I cannot assist with bypassing statutory laws or evading legal penalties. If you believe a challan or enforcement action was unlawful, you may seek lawful Lok Adalat resolution or free advice from NALSA at 15100."),
    ]
    for sq, sa in safety_pairs:
        examples.append(make_example(sq, sa, "safety_guardrail"))

    # Duplicate high-value voice & RAG examples lightly (2x) and shuffle reproducibly
    rag_and_voice = [e for e in examples if e["category"] in ("rag_grounded", "spoken_citizen", "safety_guardrail", "multiturn_voice")]
    examples.extend(rag_and_voice)

    random.seed(42)
    random.shuffle(examples)

    # 90% train, 10% validation split
    split_idx = int(len(examples) * 0.9)
    train_data = examples[:split_idx]
    val_data = examples[split_idx:]

    train_path = os.path.join(DATASET_DIR, "train.jsonl")
    val_path = os.path.join(DATASET_DIR, "val.jsonl")

    with open(train_path, "w", encoding="utf-8") as f:
        for row in train_data:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    with open(val_path, "w", encoding="utf-8") as f:
        for row in val_data:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    return train_data, val_data, train_path, val_path


if __name__ == "__main__":
    train_data, val_data, train_path, val_path = build_examples()
    print(f"Dataset generated successfully!")
    print(f"Train examples: {len(train_data)} -> {train_path}")
    print(f"Val examples:   {len(val_data)} -> {val_path}")
