"""
Adhikar Saathi - Core Retrieval & Verification Engine
Motto: "Know your rights. Find your next step."

Academic Context:
RV Institute of Technology and Management (RVITM), Bengaluru
Department of Electronics and Communication Engineering (ECE), Semester III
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

# Verified Myth vs Reality Flashcards
MYTHS_DATA = [
    {
        "id": "MYTH-1",
        "category": "Free Legal Aid",
        "myth": "Free government legal aid is only available for people living below the poverty line (BPL).",
        "reality": "FALSE. Under Section 12(c) of the Legal Services Authorities Act 1987, all women and children in India are eligible for 100% free legal aid in court regardless of their income or social status.",
        "statute": "Legal Services Authorities Act, 1987 (Section 12(c))",
        "source": "National Legal Services Authority (NALSA)",
        "source_url": "https://nalsa.gov.in",
        "icon": "⚖️"
    },
    {
        "id": "MYTH-2",
        "category": "Police & Arrest",
        "myth": "Police can detain an arrested person in the lockup for 2 to 3 days before showing them to a judge.",
        "reality": "FALSE. Under Article 22(2) of the Constitution and Section 57 of BNSS 2023 / CrPC, every arrested person MUST be produced before the nearest Judicial Magistrate within 24 hours of arrest. Holding anyone beyond 24 hours without magistrate sanction is illegal detention.",
        "statute": "Constitution of India (Art. 22) & BNSS / CrPC Sec. 57",
        "source": "Supreme Court D.K. Basu Guidelines & NHRC",
        "source_url": "https://nhrc.nic.in",
        "icon": "👮"
    },
    {
        "id": "MYTH-3",
        "category": "Cyber Fraud",
        "myth": "If money is debited in an online OTP or UPI scam, the bank has zero responsibility and you cannot recover it.",
        "reality": "FALSE. Under Reserve Bank of India (RBI) circulars, if you report an unauthorized electronic banking transaction within 3 days, customer liability is ZERO. Furthermore, dialing 1930 during the 'Golden Hour' allows cyber police to freeze defrauded funds in transit.",
        "statute": "RBI Circular on Customer Protection in Electronic Banking & IT Act 2000",
        "source": "Indian Cyber Crime Coordination Centre (I4C) & RBI",
        "source_url": "https://cybercrime.gov.in",
        "icon": "💳"
    },
    {
        "id": "MYTH-4",
        "category": "Women's Safety",
        "myth": "A woman can only file a police complaint or FIR at the specific police station where the crime occurred.",
        "reality": "FALSE. Under Indian statutory law and Supreme Court rulings, any police station is legally required to accept a 'Zero FIR' irrespective of jurisdiction, initiate initial protection, and subsequently transfer the file to the appropriate station.",
        "statute": "Supreme Court Directives & Bharatiya Nagarik Suraksha Sanhita (BNSS 2023)",
        "source": "Ministry of Women and Child Development",
        "source_url": "https://wcd.nic.in",
        "icon": "👩"
    },
    {
        "id": "MYTH-5",
        "category": "Right to Information",
        "myth": "Government departments can take several months or ignore RTI applications with no consequences.",
        "reality": "FALSE. Public Information Officers (PIO) must respond within 30 days. Crucially, if the query concerns the 'life or liberty' of an individual, the law mandates a reply within 48 hours. Unlawful delay invites personal monetary penalties on the officer.",
        "statute": "Right to Information Act, 2005 (Section 7(1) & Section 20)",
        "source": "Department of Personnel and Training & Central Information Commission",
        "source_url": "https://rti.gov.in",
        "icon": "📑"
    },
    {
        "id": "MYTH-6",
        "category": "Right to Education",
        "myth": "Private unaided schools have no legal obligation to admit children from disadvantaged backgrounds for free.",
        "reality": "FALSE. Section 12(1)(c) of the Right to Education (RTE) Act 2009 requires all private unaided schools to reserve at least 25% of entry-level seats for children from economically weaker and disadvantaged sections with zero tuition fees.",
        "statute": "Right of Children to Free and Compulsory Education Act, 2009 (Sec. 12(1)(c))",
        "source": "Ministry of Education & Supreme Court of India",
        "source_url": "https://dsel.education.gov.in",
        "icon": "🎒"
    }
]

# Verified Legal Literacy Quiz
QUIZ_QUESTIONS = [
    {
        "id": 1,
        "question": "Under Indian law, within how many hours must an arrested individual be produced before a Judicial Magistrate?",
        "options": ["12 Hours", "24 Hours (excluding travel time)", "48 Hours", "72 Hours"],
        "correct": 1,
        "explanation": "Article 22(2) of the Constitution and Section 57 of BNSS/CrPC mandate production before the nearest magistrate within 24 hours.",
        "legal_basis": "Constitution of India, Article 22(2)"
    },
    {
        "id": 2,
        "question": "Who among the following qualifies for FREE legal aid counsel in court, regardless of annual income?",
        "options": ["Corporate business executives", "All women and children", "Government officers only", "Commercial landlords"],
        "correct": 1,
        "explanation": "Under Section 12(c) of the Legal Services Authorities Act 1987, all women and children in India qualify for free legal aid irrespective of their income.",
        "legal_basis": "Legal Services Authorities Act, 1987 (Section 12(c))"
    },
    {
        "id": 3,
        "question": "What is the national toll-free helpline number to report online financial cyber fraud within the Golden Hour?",
        "options": ["100", "1930", "1098", "1915"],
        "correct": 1,
        "explanation": "Dialing 1930 connects directly to the Citizen Financial Cyber Fraud Reporting System to freeze defrauded funds in transit.",
        "legal_basis": "Ministry of Home Affairs & I4C"
    },
    {
        "id": 4,
        "question": "If an RTI query concerns the 'life or liberty' of an individual, within how much time must the officer respond?",
        "options": ["30 Days", "7 Days", "48 Hours", "24 Hours"],
        "correct": 2,
        "explanation": "Section 7(1) of the RTI Act mandates that if the information sought concerns the life or liberty of a person, it must be provided within 48 hours.",
        "legal_basis": "RTI Act, 2005 (Section 7(1))"
    },
    {
        "id": 5,
        "question": "What percentage of entry-level seats must private unaided schools reserve for disadvantaged children under the RTE Act?",
        "options": ["10%", "15%", "25%", "50%"],
        "correct": 2,
        "explanation": "Section 12(1)(c) of the RTE Act 2009 requires private unaided schools to admit at least 25% children from weaker and disadvantaged groups.",
        "legal_basis": "RTE Act, 2009 (Section 12(1)(c))"
    }
]

# Karnataka District Legal Services Authority (DLSA) Directory
KARNATAKA_DLSA_LOCATIONS = [
    {
        "district": "Bengaluru Urban",
        "office": "District Legal Services Authority, Bengaluru Urban",
        "address": "Ground Floor, City Civil Court Complex, Opp. Mysore Bank, K.G. Road, Bengaluru - 560009",
        "helpline": "080-22111714 / Toll-Free 15100",
        "services": "Free court advocates, Lok Adalat settlement, victim compensation assistance",
        "maps_query": "City Civil Court Complex, KG Road Bengaluru"
    },
    {
        "district": "Bengaluru Rural",
        "office": "District Legal Services Authority, Bengaluru Rural",
        "address": "District & Sessions Court Premises, Ring Road, Marathahalli/Yelahanka, Bengaluru",
        "helpline": "080-22111715 / Toll-Free 15100",
        "services": "Free advocate representation for rural litigants, taluk legal clinics",
        "maps_query": "District Court Bengaluru Rural"
    },
    {
        "district": "Mysuru",
        "office": "District Legal Services Authority, Mysuru",
        "address": "Law Courts Building, Malalavadi, Jayanagar, Mysuru - 570014",
        "helpline": "0821-2330130 / Toll-Free 15100",
        "services": "Free legal counsel, women legal literacy clinics, mediation",
        "maps_query": "Law Courts Building Jayanagar Mysuru"
    },
    {
        "district": "Belagavi",
        "office": "District Legal Services Authority, Belagavi",
        "address": "District Court Premises, Court Road, Belagavi - 590001",
        "helpline": "0831-2407223 / Toll-Free 15100",
        "services": "Free lawyer representation, rural dispute legal aid",
        "maps_query": "District Court Belagavi"
    },
    {
        "district": "Dharwad / Hubballi",
        "office": "District Legal Services Authority, Dharwad",
        "address": "District Court Complex, PB Road, Dharwad - 580001",
        "helpline": "0836-2448460 / Toll-Free 15100",
        "services": "Free legal counseling, labor welfare legal clinics",
        "maps_query": "District Court Complex Dharwad"
    },
    {
        "district": "Dakshina Kannada (Mangaluru)",
        "office": "District Legal Services Authority, Mangaluru",
        "address": "District Court Complex, Court Hill, Mangaluru - 575003",
        "helpline": "0824-2448111 / Toll-Free 15100",
        "services": "Free court counsel, coastal worker legal protection",
        "maps_query": "District Court Complex Mangaluru"
    }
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
        if category_filter and category_filter != "All Topics" and item.get("category") != category_filter:
            continue

        topic = item.get("topic", "")
        title = item.get("title", "")
        summary = item.get("summary", "")
        key_points = " ".join(item.get("key_points", []))
        tags = " ".join(item.get("tags", []))

        tag_tokens = {t.lower() for t in item.get("tags", [])}
        tag_overlap = query_tokens.intersection(tag_tokens)
        tag_bonus = 0.3 if tag_overlap else 0.0

        all_item_text = f"{topic} {title} {summary} {key_points} {tags}"
        item_tokens = _tokenize(all_item_text)
        token_score = len(query_tokens.intersection(item_tokens)) / len(query_tokens) if query_tokens else 0.0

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
    """Main Adhikar Saathi query interface."""
    if records is None:
        records = load_knowledge_base()

    match_result = search_knowledge_base(query, records, category_filter=category_filter)

    if not match_result:
        return FALLBACK_RESPONSE

    record, score = match_result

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
    print(f"Loaded {len(MYTHS_DATA)} Myth vs Reality flashcards.")
    print(f"Loaded {len(QUIZ_QUESTIONS)} Quiz questions.")
    print(f"Loaded {len(KARNATAKA_DLSA_LOCATIONS)} DLSA locations.")
