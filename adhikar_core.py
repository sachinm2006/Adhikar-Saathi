"""
Adhikar Saathi - Core Retrieval & Verification Engine
Motto: "Know your rights. Find your next step."

Team: Sachin Nagaraj Mevundi, Mohammed Suhail, Shreedhar Jambagi, Samyam Vinay B
Guide: Dr. Divyashree M, Dept. of ECE, RVITM Bengaluru
"""

import json
import os
import re
from difflib import SequenceMatcher
from typing import Dict, List, Optional, Tuple

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
EXPANDED_DATA_PATH = os.path.join(DATA_DIR, "rights_knowledge_base.json")
STARTER_DATA_PATH = os.path.join(DATA_DIR, "starter_rights_dataset.json")

# Verified National Helplines Directory
EMERGENCY_HELPLINES = [
    {"name": "National Legal Aid (NALSA)", "number": "15100", "description": "Free legal aid & lawyer representation across India", "category": "Legal"},
    {"name": "Women Helpline (All India)", "number": "181", "description": "24x7 support for domestic violence, abuse & harassment", "category": "Women"},
    {"name": "Cyber Financial Fraud", "number": "1930", "description": "Golden-hour reporting for bank/UPI fraud & online extortion", "category": "Cyber"},
    {"name": "Childline Emergency", "number": "1098", "description": "24x7 emergency rescue & protection for children under 18", "category": "Children"},
    {"name": "National Consumer Helpline", "number": "1915", "description": "Grievance redressal for defective goods & service fraud", "category": "Consumer"},
    {"name": "Elderline (Senior Citizens)", "number": "14567", "description": "Elder abuse reporting, pension & maintenance assistance", "category": "Seniors"},
    {"name": "National Emergency Service", "number": "112", "description": "Unified police, fire, and ambulance emergency response", "category": "Emergency"}
]

FALLBACK_RESPONSE = {
    "status": "unverified",
    "answer": (
        "I could not find a verified record matching your question in our current official rights database. "
        "To protect citizens from legal misinformation, Adhikar Saathi does not guess or generate unverified claims."
    ),
    "next_steps": [
        "Call the National Legal Services Authority (NALSA) toll-free helpline at 15100 for free advocate guidance.",
        "Visit the District Legal Services Authority (DLSA) office located in your local District Court complex.",
        "For immediate emergency or police assistance, dial 112."
    ],
    "official_sources": [
        {"name": "NALSA (National Legal Services Authority)", "url": "https://nalsa.gov.in"},
        {"name": "National Human Rights Commission (NHRC)", "url": "https://nhrc.nic.in"},
        {"name": "India Code (Legislative Repository)", "url": "https://indiacode.nic.in"}
    ]
}


def load_knowledge_base() -> List[Dict]:
    """Load the verified human rights dataset from JSON, preferring the expanded base."""
    target_path = EXPANDED_DATA_PATH if os.path.exists(EXPANDED_DATA_PATH) else STARTER_DATA_PATH
    if not os.path.exists(target_path):
        return []
    with open(target_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _tokenize(text: str) -> set:
    """Extract cleaned lowercase meaningful word tokens."""
    tokens = re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())
    stopwords = {
        "a", "an", "the", "in", "on", "of", "and", "is", "are", "to", "for",
        "what", "how", "can", "i", "do", "my", "me", "under", "indian", "india",
        "get", "tell", "give", "help", "about", "with", "there"
    }
    return {t for t in tokens if t not in stopwords}


def search_knowledge_base(
    query: str,
    records: Optional[List[Dict]] = None,
    category_filter: Optional[str] = None,
    threshold: float = 0.35
) -> Optional[Tuple[Dict, float]]:
    """
    Search the curated knowledge base for the best matching verified record.
    Returns (record, score) or None if below confidence threshold.
    """
    if records is None:
        records = load_knowledge_base()

    query_tokens = _tokenize(query)
    if not query_tokens:
        return None

    best_record = None
    best_score = 0.0

    for item in records:
        # Category filter check
        if category_filter and category_filter != "All Topics" and item.get("category") != category_filter:
            continue

        # Extract searchable text
        topic = item.get("topic", "")
        title = item.get("title", "")
        summary = item.get("summary", "")
        key_points = " ".join(item.get("key_points", []))
        tags = " ".join(item.get("tags", []))

        # Check direct tag match (high precision)
        tag_tokens = {t.lower() for t in item.get("tags", [])}
        tag_overlap = query_tokens.intersection(tag_tokens)
        tag_bonus = 0.3 if tag_overlap else 0.0

        # Token intersection
        all_item_text = f"{topic} {title} {summary} {key_points} {tags}"
        item_tokens = _tokenize(all_item_text)
        token_score = len(query_tokens.intersection(item_tokens)) / len(query_tokens) if query_tokens else 0.0

        # String similarity on title & topic
        title_sim = SequenceMatcher(None, query.lower(), title.lower()).ratio()
        topic_sim = SequenceMatcher(None, query.lower(), topic.lower()).ratio()

        combined_score = (token_score * 0.5) + (max(title_sim, topic_sim) * 0.25) + tag_bonus

        if combined_score > best_score:
            best_score = combined_score
            best_record = item

    if best_score >= threshold and best_record:
        return best_record, min(best_score, 1.0)
    return None


def generate_response(
    query: str,
    category_filter: Optional[str] = None,
    language: str = "English",
    records: Optional[List[Dict]] = None
) -> Dict:
    """
    Main Adhikar Saathi query interface.
    """
    if records is None:
        records = load_knowledge_base()

    match_result = search_knowledge_base(query, records, category_filter=category_filter)

    if not match_result:
        return FALLBACK_RESPONSE

    record, score = match_result

    # Select summary based on language choice
    if language == "Kannada (ಕನ್ನಡ)" and record.get("summary_kn"):
        explanation = record.get("summary_kn")
    elif language == "Hindi (हिंदी)" and record.get("summary_hi"):
        explanation = record.get("summary_hi")
    else:
        explanation = record.get("summary")

    return {
        "status": "verified",
        "id": record.get("id"),
        "matched_topic": record.get("topic"),
        "category": record.get("category"),
        "title": record.get("title"),
        "legal_basis": record.get("legal_basis"),
        "simple_explanation": explanation,
        "summary_en": record.get("summary"),
        "summary_kn": record.get("summary_kn", ""),
        "summary_hi": record.get("summary_hi", ""),
        "key_rights": record.get("key_points", []),
        "practical_next_steps": record.get("next_steps", []),
        "helpline": record.get("helpline"),
        "source": {
            "name": record.get("official_source_name"),
            "url": record.get("official_source_url"),
            "verified_date": record.get("verification_date")
        },
        "confidence_score": round(score, 2)
    }


def get_all_categories() -> List[str]:
    """Retrieve distinct categories from the database."""
    records = load_knowledge_base()
    categories = sorted(list({r.get("category", "General") for r in records}))
    return ["All Topics"] + categories


if __name__ == "__main__":
    records = load_knowledge_base()
    print(f"Loaded {len(records)} verified records from Adhikar Saathi Knowledge Base.")
    test_queries = [
        "Someone took money from my bank account via OTP fraud",
        "My husband is physically hurting me and threatening eviction",
        "I bought a mobile phone and the seller refuses to replace defective screen",
        "Police arrested my brother without telling reason",
        "Can I register a spaceship under maritime law?"
    ]
    for q in test_queries:
        print(f"\nQ: {q}")
        res = generate_response(q, records=records)
        print(f"Status: {res['status']} | Topic: {res.get('matched_topic', 'None')} | Score: {res.get('confidence_score', 0)}")
