"""
Adhikar Saathi (अधिकार साथी) - National Legal Aid & Statutory Guidance System
Republic of India • Uniformly Enforceable Across All 28 States & 8 Union Territories
Motto: "Know your rights. Find your next step."
Curated strictly from Gazette statutes of India (India Code, NALSA, NHRC).
"""

import json
import os
import re
from difflib import SequenceMatcher
from typing import Dict, List, Optional, Tuple

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
EXPANDED_DATA_PATH = os.path.join(DATA_DIR, "rights_knowledge_base.json")
STARTER_DATA_PATH = os.path.join(DATA_DIR, "starter_rights_dataset.json")

# Verified National Helplines Directory (Pan-India Toll-Free Services)
EMERGENCY_HELPLINES = [
    {"name": "National Legal Aid (NALSA)", "number": "15100", "description": "Free legal counsel & advocate representation across all 28 States & 8 UTs", "category": "Legal"},
    {"name": "National Tele-Law Scheme", "number": "14434", "description": "Free advocate advice via video link across 2.5 lakh gram panchayats", "category": "Legal"},
    {"name": "Cyber Financial Fraud (I4C)", "number": "1930", "description": "Golden-hour reporting for bank/UPI fraud & account freezing nationwide", "category": "Cyber"},
    {"name": "Women Helpline (All India)", "number": "181", "description": "24x7 emergency support for domestic violence, abuse & harassment nationwide", "category": "Women"},
    {"name": "Emergency Response (ERSS)", "number": "112", "description": "Pan-India unified emergency response (Police, Fire, Ambulance)", "category": "Emergency"},
    {"name": "Childline Emergency", "number": "1098", "description": "24x7 emergency rescue & protection for children under 18 nationwide", "category": "Children"},
    {"name": "National Consumer Helpline", "number": "1915", "description": "Pan-India grievance redressal for consumer fraud & defective goods", "category": "Consumer"},
    {"name": "Elderline (Senior Citizens)", "number": "14567", "description": "Nationwide elder abuse reporting, pension & maintenance assistance", "category": "Seniors"}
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

# Verified Legal Literacy Quiz Rounds Metadata
QUIZ_ROUNDS = [
    {
        "id": 1,
        "title": "Police & Constitutional Safeguards",
        "short_title": "Police & Constitution",
        "description": "Fundamental constitutional rights under Articles 20-22, arrest memo procedures, zero FIR, and custody protections.",
        "icon": "bi-shield-shaded",
        "badge": "Round 1"
    },
    {
        "id": 2,
        "title": "Free Legal Aid & Court Access",
        "short_title": "Legal Aid & Courts",
        "description": "NALSA statutory eligibility, Lok Adalat settlement finality, RTI emergency timelines, and indigent court filing.",
        "icon": "bi-building-check",
        "badge": "Round 2"
    },
    {
        "id": 3,
        "title": "Digital Security & Consumer Protections",
        "short_title": "Cyber & Consumer",
        "description": "National cyber fraud helpline 1930, zero bank liability rules, e-Daakhil online portal, and refund guarantees.",
        "icon": "bi-shield-lock-fill",
        "badge": "Round 3"
    },
    {
        "id": 4,
        "title": "Women, Child & Social Welfare Entitlements",
        "short_title": "Women & Social Welfare",
        "description": "Domestic violence shared residence rights, RTE 25% admission quota, maternity leave, and POCSO reporting duties.",
        "icon": "bi-people-fill",
        "badge": "Round 4"
    }
]

# Verified Legal Literacy Assessment Questions (4 Thematic Rounds, 20 Verified Statutory Questions)
QUIZ_QUESTIONS = [
    # ---------- ROUND 1: POLICE & CONSTITUTIONAL SAFEGUARDS ----------
    {
        "id": 1,
        "round": 1,
        "question": "Under Indian law, within how many hours must an arrested individual be produced before a Judicial Magistrate?",
        "options": ["12 Hours", "24 Hours (excluding travel time)", "48 Hours", "72 Hours"],
        "correct": 1,
        "explanation": "Article 22(2) of the Constitution and Section 57 of BNSS/CrPC mandate production before the nearest magistrate within 24 hours.",
        "legal_basis": "Constitution of India, Article 22(2) & BNSS Section 57"
    },
    {
        "id": 2,
        "round": 1,
        "question": "Can a woman be arrested by police between sunset and sunrise in ordinary circumstances?",
        "options": [
            "Yes, at any time of night without special permission",
            "No, except in exceptional circumstances with prior written permission of a Judicial Magistrate",
            "Only if female constables are present without magistrate permission",
            "Only on public holidays"
        ],
        "correct": 1,
        "explanation": "Except in exceptional circumstances, no woman can be arrested between sunset and sunrise without prior written permission of a Judicial Magistrate.",
        "legal_basis": "Code of Criminal Procedure Section 46(4) / BNSS Section 43(5)"
    },
    {
        "id": 3,
        "round": 1,
        "question": "What is an 'Arrest Memo' that police officers are statutorily required to prepare during an arrest?",
        "options": [
            "An informal internal police diary note",
            "A mandatory formal document countersigned by at least one witness/family member and the arrested person",
            "A cash bail bond deposited in court",
            "A public media press release"
        ],
        "correct": 1,
        "explanation": "Under the Supreme Court D.K. Basu guidelines, police must prepare an arrest memo specifying time and date, countersigned by a witness and the arrestee.",
        "legal_basis": "Supreme Court of India (D.K. Basu v. State of West Bengal) & BNSS Section 47"
    },
    {
        "id": 4,
        "round": 1,
        "question": "What is a 'Zero FIR' under Indian criminal jurisprudence?",
        "options": [
            "An FIR with zero named accused persons",
            "An FIR registered at any police station regardless of territorial jurisdiction, later transferred to the appropriate jurisdiction",
            "An FIR automatically quashed by the magistrate",
            "A private civil court petition"
        ],
        "correct": 1,
        "explanation": "A Zero FIR allows a victim to register a cognizable offense at ANY police station irrespective of territorial jurisdiction to prevent delay in investigation.",
        "legal_basis": "Ministry of Home Affairs Advisory & Supreme Court Guidelines"
    },
    {
        "id": 5,
        "round": 1,
        "question": "Under Article 20(3) of the Indian Constitution, what fundamental protection is guaranteed to an accused individual?",
        "options": [
            "Right to free private hospital care",
            "Protection against being compelled to be a witness against oneself (Right against Self-Incrimination)",
            "Automatic permanent exemption from court appearances",
            "Right to choose one's own trial judge"
        ],
        "correct": 1,
        "explanation": "Article 20(3) establishes the fundamental protection against self-incrimination: no person accused of any offense can be compelled to be a witness against themselves.",
        "legal_basis": "Constitution of India, Article 20(3)"
    },

    # ---------- ROUND 2: FREE LEGAL AID & COURT ACCESS ----------
    {
        "id": 6,
        "round": 2,
        "question": "Who among the following qualifies for FREE legal aid counsel in court, regardless of annual income?",
        "options": [
            "Corporate executives and company directors",
            "All women and children",
            "Government officers and public servants only",
            "Commercial property landlords"
        ],
        "correct": 1,
        "explanation": "Under Section 12(c) of the Legal Services Authorities Act 1987, all women and children in India qualify for free legal aid irrespective of their income.",
        "legal_basis": "Legal Services Authorities Act, 1987 (Section 12(c))"
    },
    {
        "id": 7,
        "round": 2,
        "question": "What is the nationwide toll-free citizen helpline operated by NALSA to access 24/7 free legal assistance?",
        "options": ["100", "15100", "1098", "1930"],
        "correct": 1,
        "explanation": "15100 is the official nationwide toll-free citizen helpline operated by NALSA to connect citizens with District Legal Services Authorities.",
        "legal_basis": "National Legal Services Authority (NALSA)"
    },
    {
        "id": 8,
        "round": 2,
        "question": "What is the legal status of an award or settlement decree passed by a Lok Adalat?",
        "options": [
            "It is an interim recommendation that can be appealed in High Court",
            "It is deemed a final decree of a Civil Court and NO appeal lies against it",
            "It is non-binding and either party can cancel it within 10 days",
            "It requires formal ratification from the State Governor"
        ],
        "correct": 1,
        "explanation": "Under Section 21 of the LSA Act, every award of a Lok Adalat is deemed a final decree of a civil court, and no appeal lies against it in any court.",
        "legal_basis": "Legal Services Authorities Act, 1987 (Section 21)"
    },
    {
        "id": 9,
        "round": 2,
        "question": "If an RTI query concerns the 'life or liberty' of an individual, within what statutory timeframe must the Public Information Officer respond?",
        "options": ["30 Days", "7 Days", "48 Hours", "24 Hours"],
        "correct": 2,
        "explanation": "Section 7(1) of the RTI Act mandates that if the information sought concerns the life or liberty of a person, it must be provided within 48 hours.",
        "legal_basis": "Right to Information Act, 2005 (Section 7(1))"
    },
    {
        "id": 10,
        "round": 2,
        "question": "Can an indigent (economically distressed) citizen institute a civil court suit without paying initial court fees?",
        "options": [
            "No, court fees can never be waived under any circumstance",
            "Yes, under Order 33 of the Code of Civil Procedure (Suit by Indigent Persons)",
            "Only if approved by the State Chief Minister",
            "Only for motor vehicle accident claims"
        ],
        "correct": 1,
        "explanation": "Order 33 of CPC allows persons who do not possess sufficient means to pay prescribed court fees to institute suits as indigent persons.",
        "legal_basis": "Code of Civil Procedure, 1908 (Order 33)"
    },

    # ---------- ROUND 3: DIGITAL SECURITY & CONSUMER RIGHTS ----------
    {
        "id": 11,
        "round": 3,
        "question": "What is the national emergency citizen helpline to report online financial cyber fraud within the crucial 'Golden Hour'?",
        "options": ["100", "1930", "1091", "181"],
        "correct": 1,
        "explanation": "Dialing 1930 connects directly to the Citizen Financial Cyber Fraud Reporting System to freeze defrauded funds in transit across banking channels.",
        "legal_basis": "Ministry of Home Affairs & Indian Cybercrime Coordination Centre (I4C)"
    },
    {
        "id": 12,
        "round": 3,
        "question": "Under Reserve Bank of India (RBI) circulars, what is a customer's liability if an unauthorized electronic banking fraud is reported within 3 working days?",
        "options": [
            "100% liability of the lost amount",
            "Zero Liability (Nil)",
            "Fixed penalty of ₹5,000",
            "50% liability shared with the merchant"
        ],
        "correct": 1,
        "explanation": "Under RBI circular DBR.No.Leg.BC.78/2017-18, if an unauthorized electronic transaction occurs due to third-party breach and is reported within 3 days, customer liability is Zero.",
        "legal_basis": "RBI Customer Protection Guidelines (Circular DBR.No.Leg.BC.78/2017-18)"
    },
    {
        "id": 13,
        "round": 3,
        "question": "Under the Consumer Protection Act 2019, can a retail merchant force a consumer to accept a 'Credit Note' instead of a cash refund for defective goods?",
        "options": [
            "Yes, stores have an absolute right to issue only credit notes",
            "No, consumers have a statutory right to a full monetary refund for defective goods or deficient services",
            "Only on items purchased during festival discounts",
            "Only if stated in fine print on the bill receipt"
        ],
        "correct": 1,
        "explanation": "Under the Consumer Protection Act 2019, denying a monetary refund and forcing a consumer to accept a store credit note for defective goods is an unfair trade practice.",
        "legal_basis": "Consumer Protection Act, 2019 (Sections 2(47) & 39)"
    },
    {
        "id": 14,
        "round": 3,
        "question": "What is the official Government of India portal for filing consumer complaints online without physically traveling to a consumer dispute commission?",
        "options": [
            "e-Courts Portal",
            "e-Daakhil (edaakhil.nic.in)",
            "Parivahan Sewa",
            "UMANG Legal"
        ],
        "correct": 1,
        "explanation": "The e-Daakhil portal (edaakhil.nic.in) enables citizens to file consumer complaints, submit digital affidavits, and pay fees online across National, State, and District Commissions.",
        "legal_basis": "National Consumer Disputes Redressal Commission (NCDRC)"
    },
    {
        "id": 15,
        "round": 3,
        "question": "Under Section 66D of the Information Technology Act 2000, what is the criminal penalty for cheating by personation using computer resources (e.g. phishing, impersonation)?",
        "options": [
            "Imprisonment up to 3 years and fine up to ₹1 Lakh",
            "A verbal police counseling warning only",
            "Temporary suspension of broadband connection",
            "Community service for 14 days"
        ],
        "correct": 0,
        "explanation": "Section 66D prescribes imprisonment for a term which may extend to three years and fine up to one lakh rupees for cheating by personation using any computer resource.",
        "legal_basis": "Information Technology Act, 2000 (Section 66D)"
    },

    # ---------- ROUND 4: WOMEN, CHILD & SOCIAL WELFARE ----------
    {
        "id": 16,
        "round": 4,
        "question": "Under the Protection of Women from Domestic Violence Act 2005 (PWDVA), does a woman have the legal right to reside in a shared household even if she holds no ownership title?",
        "options": [
            "No, only registered property owners have residency rights",
            "Yes, Section 17 guarantees a statutory right to reside in the shared household regardless of title",
            "Only if immediate in-laws execute a written consent deed",
            "Only for 30 days following marital separation"
        ],
        "correct": 1,
        "explanation": "Section 17 guarantees every woman in a domestic relationship the right to reside in the shared household, and she cannot be evicted except in accordance with procedure established by law.",
        "legal_basis": "PWDVA, 2005 (Section 17) & Supreme Court (Satish Chander Ahuja v. Sneha Ahuja)"
    },
    {
        "id": 17,
        "round": 4,
        "question": "Under the Right to Education (RTE) Act 2009, what percentage of entry-level seats must private unaided schools reserve for disadvantaged children?",
        "options": ["10%", "15%", "25%", "50%"],
        "correct": 2,
        "explanation": "Section 12(1)(c) of the RTE Act 2009 mandates private unaided non-minority schools to admit at least 25% children belonging to weaker and disadvantaged groups in Class 1/entry level.",
        "legal_basis": "RTE Act, 2009 (Section 12(1)(c))"
    },
    {
        "id": 18,
        "round": 4,
        "question": "Under the Maternity Benefit (Amendment) Act 2017, what is the statutory paid maternity leave entitlement for women employees for their first two surviving children?",
        "options": [
            "12 Weeks",
            "16 Weeks",
            "26 Weeks (approx. 6 months)",
            "52 Weeks"
        ],
        "correct": 2,
        "explanation": "The 2017 Amendment expanded paid maternity leave from 12 weeks to 26 weeks for women working in establishments employing 10 or more persons.",
        "legal_basis": "Maternity Benefit (Amendment) Act, 2017 (Section 5)"
    },
    {
        "id": 19,
        "round": 4,
        "question": "Under Section 19 of the POCSO Act 2012, is any citizen who has apprehension or knowledge that a child is being abused legally obligated to report it?",
        "options": [
            "Reporting is purely optional and discretionary",
            "Yes, reporting is mandatory; failure to report is punishable under Section 21 with imprisonment up to 6 months",
            "Only school principals are required to report",
            "Only immediate blood relatives can lodge a report"
        ],
        "correct": 1,
        "explanation": "Section 19 makes reporting mandatory for any person who knows or suspects child sexual abuse, and Section 21 criminalizes failure to report with imprisonment or fine.",
        "legal_basis": "POCSO Act, 2012 (Sections 19 & 21)"
    },
    {
        "id": 20,
        "round": 4,
        "question": "Under the Maintenance and Welfare of Parents and Senior Citizens Act 2007, where can an elderly parent apply if their adult children neglect to provide maintenance?",
        "options": [
            "Directly to the Supreme Court of India only",
            "To the specialized Maintenance Tribunal presided over by the Sub-Divisional Magistrate (SDM)",
            "To a commercial arbitration tribunal",
            "To the municipal revenue tax counter"
        ],
        "correct": 1,
        "explanation": "Senior citizens can file a summary application before the Maintenance Tribunal (SDM court) without complex civil court procedures to secure monthly maintenance allowances from adult children.",
        "legal_basis": "Maintenance and Welfare of Parents and Senior Citizens Act, 2007 (Section 7)"
    }
]

# Pan-India Multi-Lingual Statutory Summaries (Major Official Indian Languages)
LOCALIZED_SUMMARIES = {
    "RIGHT-001": {
        "ta": "இந்திய சட்டத்தின்படி, வழக்கறிஞர் கட்டணம் செலுத்த முடியாத எவரும் நீதிமன்றத்தில் 100% இலவச சட்ட உதவி மற்றும் ஆலோசனையைப் பெற முழு சட்டபூர்வ உரிமை உண்டு. (15100 NALSA)",
        "te": "భారతీయ చట్టం ప్రకారం, న్యాయవాదిని భరించలేని ఏ పౌరుడికైనా కోర్టులో ఉచిత న్యాయ సహాయం మరియు న్యాయవాది ప్రాతినిధ్యం పొందే చట్టబద్ధమైన హక్కు ఉంది. (15100 NALSA)",
        "mr": "भारतीय कायद्यानुसार, ज्यांना वकिलाचा खर्च परवडत नाही, अशा प्रत्येक नागरिकाला न्यायालयात मोफत कायदेशीर सल्ला आणि वकील मिळण्याचा वैधानिक अधिकार आहे. (15100 NALSA)",
        "bn": "ভারতীয় আইন অনুযায়ী, যারা উকিল নিয়োগের খরচ বহন করতে পারেন না, তারা আদালতে বিনামূল্যে আইনি সহায়তা এবং সরকারি প্যানেল আইনজীবী পাওয়ার অধিকারী। (15100 NALSA)",
        "gu": "ભારતીય કાયદા હેઠળ, વકીલની ફી ન ભરી શકતા કોઈપણ નાગરિકને કોર્ટમાં મફત કાનૂની સહાય અને સરકારી વકીલ મેળવવાનો કાનૂની અધિકાર છે. (15100 NALSA)",
        "hi": "भारतीय कानून के तहत, जो लोग वकील का खर्च नहीं उठा सकते, उन्हें अदालत में मुफ्त कानूनी सहायता और सरकारी वकील पाने का पूर्ण अधिकार है। (15100 NALSA)",
        "kn": "ಭಾರತೀಯ ಕಾನೂನಿನ ಪ್ರಕಾರ, ವಕೀಲರನ್ನು ನೇಮಿಸಿಕೊಳ್ಳಲು ಸಾಧ್ಯವಾಗದ ಪ್ರತಿಯೊಬ್ಬ ನಾಗರಿಕನಿಗೂ ನ್ಯಾಯಾಲಯದಲ್ಲಿ ಉಚಿತ ಕಾನೂನು ನೆರವು ಪಡೆಯುವ ಹಕ್ಕಿದೆ. (15100 NALSA)"
    },
    "RIGHT-002": {
        "ta": "காவல்துறை உங்களைக் கைது செய்தால், கைதுக்கான காரணத்தை உடனடியாக அறியவும், குடும்பத்திற்கு தகவல் தெரிவிக்கவும், 24 மணி நேரத்திற்குள் மாஜிஸ்திரேட் முன் ஆஜர்படுத்தப்படவும் உங்களுக்கு அரசியலமைப்பு உரிமை உள்ளது.",
        "te": "పోలీసులు అరెస్టు చేస్తే, అరెస్టు కారణం తెలుసుకోవడానికి, కుటుంబానికి సమాచారం ఇవ్వడానికి మరియు 24 గంటల్లో మేజిస్ట్రేట్ ముందు హాజరుపరచడానికి మీకు రాజ్యాంగ హక్కులు ఉన్నాయి.",
        "mr": "पोलिसांनी अटक केल्यास, अटकेचे कारण जाणून घेणे, कुटुंबाला कळवणे आणि २४ तासांच्या आत न्यायाधीशांसमोर हजर केले जाणे हा तुमचा मूलभूत घटनात्मक अधिकार आहे.",
        "bn": "পুলিশ গ্রেপ্তার করলে, গ্রেপ্তারের কারণ জানার, পরিবারকে অবিলম্বে অবহিত করার এবং ২৪ ঘণ্টার মধ্যে ম্যাজিস্ট্রেটের সামনে হাজির করার আইনি অধিকার আপনার রয়েছে।",
        "gu": "પોલીસ ધરપકડ કરે ત્યારે ધરપકડનું કારણ જાણવાનો, પરિવારને જાણ કરવાનો અને 24 કલાકમાં મેજિસ્ટ્રેટ સમક્ષ હાજર થવાનો મૂળભૂત અધિકાર છે.",
        "hi": "यदि पुलिस आपको गिरफ्तार करती है, तो आपको गिरफ्तारी का कारण जानने, परिवार को सूचित करने और 24 घंटे के भीतर मजिस्ट्रेट के सामने पेश होने का संवैधानिक अधिकार है।",
        "kn": "ಪೊಲೀಸರು ನಿಮ್ಮನ್ನು ಬಂಧಿಸಿದಾಗ ಬಂಧನದ ಕಾರಣ ತಿಳಿಯಲು, ಕುಟುಂಬದವರಿಗೆ ಮಾಹಿತಿ ನೀಡಲು ಮತ್ತು 24 ಗಂಟೆಗಳಲ್ಲಿ ನ್ಯಾಯಾಧೀಶರ ಮುಂದೆ ಹಾಜರುಪಡಿಸಲು ಕಾನೂನಿನಲ್ಲಿ ಸ್ಪಷ್ಟ ಹಕ್ಕುಗಳಿವೆ."
    },
    "RIGHT-003": {
        "ta": "தகவல் அறியும் உரிமைச் சட்டம் 2005-ன் கீழ், குடிமக்கள் எந்தவொரு அரசு அலுவலகத்தின் பதிவுகளையும் கோப்புகளையும் பார்வையிட உரிமை உண்டு. 30 நாட்களுக்குள் (உயிர் மற்றும் சுதந்திரத்திற்கு 48 மணி நேரத்திற்குள்) தகவல் வழங்கப்பட வேண்டும்.",
        "te": "సమాచార హక్కు చట్టం 2005 ప్రకారం, పౌరులు ప్రభుత్వ రికార్డులను పరిశీలించవచ్చు. 30 రోజుల్లో (జీవించే హక్కుకు 48 గంటల్లో) సమాచారం ఇవ్వడం తప్పనిసరి.",
        "mr": "माहिती अधिकार कायदा २००५ नुसार, कोणत्याही सरकारी कार्यालयातील नोंदी तपासण्याचा नागरिकांना अधिकार आहे. ३० दिवसांत (जीवन व स्वातंत्र्यासाठी ४८ तासांत) माहिती मिळणे बंधनकारक आहे.",
        "bn": "তথ্য জানার অধিকার আইন ২০০৫ অনুসারে, নাগরিকরা সরকারি নথি খতিয়ে দেখার অধিকার রাখেন। ৩০ দিনের মধ্যে (জীবন ও স্বাধীনতার ক্ষেত্রে ৪৮ ঘণ্টায়) তথ্য দেওয়া বাধ্যতামূলক।",
        "gu": "માહિતી અધિકાર અધિનિયમ 2005 હેઠળ સરકારી કચેરીઓના રેકોર્ડ્સ જોવાનો અધિકાર છે. 30 દિવસમાં (જીવન અને સ્વતંત્રતા માટે 48 કલાકમાં) માહિતી આપવી ફરજિયાત છે.",
        "hi": "सूचना का अधिकार (RTI) 2005 के तहत नागरिक किसी भी सरकारी रिकॉर्ड का निरीक्षण कर सकते हैं। 30 दिन (जीवन-स्वतंत्रता में 48 घंटे) के भीतर जानकारी अनिवार्य है।",
        "kn": "ಮಾಹಿತಿ ಹಕ್ಕು ಕಾಯ್ದೆ 2005 ರ ಅಡಿಯಲ್ಲಿ, ಸಾರ್ವಜನಿಕರು ಸರ್ಕಾರಿ ಕಡತಗಳನ್ನು ಪರಿಶೀಲಿಸುವ ಹಕ್ಕನ್ನು ಹೊಂದಿದ್ದಾರೆ. 30 ದಿನಗಳಲ್ಲಿ ಮಾಹಿತಿ ಒದಗಿಸುವುದು ಕಡ್ಡಾಯವಾಗಿದೆ."
    },
    "RIGHT-004": {
        "ta": "குடும்ப வன்முறைச் சட்டம் பிரிவு 17-ன் கீழ், ஒரு பெண் பகிர்ந்த குடும்ப வீட்டில் வசிக்கும் முழு உரிமையைப் பெற்றுள்ளார். சட்ட நடைமுறையின்றி அவரை வெளியேற்ற முடியாது.",
        "te": "గృహ హింస చట్టం సెక్షన్ 17 ప్రకారం, ఒక మహిళకు ఉమ్మడి నివాస గృహంలో నివసించే సంపూర్ణ హక్కు ఉంది. చట్టబద్ధమైన ఆదేశం లేకుండా ఆమెను ఖాళీ చేయించలేరు.",
        "mr": "कौटुंबिक हिंसाचार कायदा कलम १७ नुसार, महिलेला सामायिक घरात राहण्याचा कायदेशीर अधिकार आहे. न्यायालयाच्या आदेशाशिवाय तिला घराबाहेर काढता येत नाही.",
        "bn": "গার্হস্থ্য হিংসা আইনের ১৭ ধারা অনুযায়ী, একজন মহিলার যৌথ পারিবারিক ঘরে বসবাস করার আইনগত অধিকার রয়েছে। আইনানুগ প্রক্রিয়া ছাড়া তাকে উচ্ছেদ করা যাবে না।",
        "gu": "ઘરેલું હિંસા અધિનિયમ કલમ 17 હેઠળ મહિલાને સંયુક્ત ઘરમાં રહેવાનો કાનૂની હક છે. કાયદાકીય પ્રક્રિયા વિના તેને બહાર કાઢી શકાતી નથી.",
        "hi": "घरेलू हिंसा अधिनियम की धारा 17 के तहत, महिला को साझे घर में रहने का अधिकार है। उसे कानूनी प्रक्रिया के बिना घर से नहीं निकाला जा सकता।",
        "kn": "ಗೃಹ ಹಿಂಸಾಚಾರ ಕಾಯ್ದೆಯಡಿ, ಮಹಿಳೆಗೆ ಹಂಚಿಕೆಯ ಮನೆಯಲ್ಲಿ ವಾಸಿಸುವ ಸಂಪೂರ್ಣ ಹಕ್ಕಿದೆ. ಕಾನೂನು ಪ್ರಕ್ರಿಯೆಯಿಲ್ಲದೆ ಆಕೆಯನ್ನು ಹೊರಹಾಕಲಾಗುವುದಿಲ್ಲ."
    },
    "RIGHT-005": {
        "ta": "நுகர்வோர் பாதுகாப்பு சட்டம் 2019-ன் கீழ், குறைபாடுள்ள பொருளுக்கு கிரெடிட் நோட்டை ஏற்கும்படி கட்டாயப்படுத்த முடியாது; முழு பணத்தைத் திரும்பப் பெற உரிமை உண்டு.",
        "te": "వినియోగదారుల రక్షణ చట్టం 2019 ప్రకారం, లోపభూయిష్ట వస్తువులకు క్రెడిట్ నోట్ బలవంతం చేయలేరు; పూర్తి నగదు రీఫండ్ పొందే హక్కు ఉంది.",
        "mr": "ग्राहक संरक्षण कायदा २०१९ नुसार, सदोष वस्तूसाठी स्टोअर क्रेडिट नोट स्वीकारण्याची सक्ती केली जाऊ शकत नाही; पूर्ण रोख परतावा मिळण्याचा वैधानिक अधिकार आहे.",
        "bn": "ভোক্তা সুরক্ষা আইন ২০১৯ অনুসারে, ত্রুটিযুক্ত পণ্যের জন্য ক্রেডিট নোট নিতে বাধ্য করা যায় না; সম্পূর্ণ টাকা ফেরত পাওয়ার আইনি অধিকার রয়েছে।",
        "gu": "ગ્રાહક સુરક્ષા અધિનિયમ 2019 હેઠળ ખામીયુક્ત સામાન માટે ક્રેડિટ નોટ સ્વીકારવાની ફરજ પાડી શકાતી નથી; સંપૂર્ણ રિફંડ મેળવવાનો હક છે.",
        "hi": "उपभोक्ता संरक्षण कानून के तहत, खराब सामान या सेवा की कमी पर आपको पूरा पैसा वापस (रिफंड) पाने का अधिकार है; दुकानदार क्रेडिट नोट थोप नहीं सकता।",
        "kn": "ದೋಷಯುಕ್ತ ಸರಕುಗಳಿಗೆ ಹಣ ಮರುಪಾವತಿ ಪಡೆಯಲು ಗ್ರಾಹಕರಿಗೆ ಹಕ್ಕಿದೆ. ಕ್ರೆಡಿಟ್ ನೋಟ್ ತೆಗೆದುಕೊಳ್ಳಲು ಅಂಗಡಿಯವರು ಒತ್ತಾಯಿಸುವಂತಿಲ್ಲ."
    },
    "RIGHT-006": {
        "ta": "ஆன்லைன் வங்கி அல்லது யுபிஐ மோசடியில் பணம் இழந்தால், கோல்டன் ஹவரில் 1930 என்ற எண்ணை டயல் செய்வதன் மூலம் பணப் பரிமாற்றத்தை முடக்கலாம். 3 நாட்களுக்குள் அறிவித்தால் நுகர்வோர் பொறுப்பு பூஜ்ஜியம்.",
        "te": "ఆన్‌లైన్ లేదా యూపీఐ మోసంలో డబ్బు పోతే, గోల్డెన్ అవర్‌లో 1930 కి కాల్ చేసి నిధులను స్తంభింపజేయవచ్చు. 3 రోజుల్లో బ్యాంకుకు నివేదిస్తే కస్టమర్ బాధ్యత సున్నా.",
        "mr": "ऑनलाइन सायबर किंवा युपीआय फसवणूक झाल्यास, 'गोल्डन अवर' मध्ये त्वरित 1930 डायल करून पैसे फ्रीज करा. ३ दिवसांत तक्रार केल्यास ग्राहकाचे शून्य दायित्व असते.",
        "bn": "অনলাইন ব্যাংকিং বা ইউপিআই জালিয়াতিতে টাকা কাটা গেলে, গোল্ডেন আওয়ারের মধ্যে ১৯৩০ নম্বরে কল করে টাকা আটকে দিন। ৩ দিনের মধ্যে জানালে গ্রাহকের কোনো ক্ষতিপূরণ দায় থাকে না।",
        "gu": "ઓનલાઇન કે યુપીઆઈ ફ્રોડ થાય ત્યારે ગોલ્ડન અવરમાં 1930 ડાયલ કરીને નાણાં ટ્રાન્ઝિટમાં ફ્રીઝ કરાવો. 3 દિવસમાં જાણ કરવાથી ગ્રાહકની જવાબદારી શૂન્ય ગણાય છે.",
        "hi": "यदि आपके बैंक खाते या UPI से धोखाधड़ी से पैसे कट जाएं, तो गोल्डन ऑवर में 1930 पर कॉल करें। 3 दिन में सूचित करने पर आपकी कोई देनदारी नहीं होती।",
        "kn": "ಆನ್‌ಲೈನ್ ಅಥವಾ ಯುಪಿಐ ವಂಚನೆಯಲ್ಲಿ ಹಣ ಕಳೆದುಕೊಂಡರೆ, ಗೋಲ್ಡನ್ ಅವರ್‌ನಲ್ಲಿ 1930 ಗೆ ಕರೆ ಮಾಡಿ ಹಣವನ್ನು ಫ್ರೀಜ್ ಮಾಡಬಹುದು. 3 ದಿನದಲ್ಲಿ ತಿಳಿಸಿದರೆ ಗ್ರಾಹಕರ ಹೊಣೆಗಾರಿಕೆ ಶೂನ್ಯ."
    },
    "RIGHT-007": {
        "ta": "போக்சோ (POCSO) சட்டம் மற்றும் சிறார் நீதிச் சட்டத்தின் கீழ், குழந்தைகளுக்கு எதிரான துஷ்பிரயோகங்களை மறைக்காமல் புகாரளிப்பது சட்டபூர்வ கடமையாகும். அவசர உதவிக்கு 1098.",
        "te": "పోక్సో (POCSO) చట్టం కింద పిల్లలపై వేధింపులను వెంటనే రిపోర్ట్ చేయడం తప్పనిసరి. బాధితులకు ఉచిత న్యాయ సంరక్షణ మరియు చైల్డ్‌లైన్ 1098 మద్దతు లభిస్తుంది.",
        "mr": "पोक्सो (POCSO) कायद्यांतर्गत बालकांवरील अत्याचाराची माहिती पोलिसांना देणे कायदेशीर बंधनकारक आहे. आपत्कालीन मदतीसाठी चाईल्डलाईन १०९८ उपलब्ध आहे.",
        "bn": "পোকসো (POCSO) আইনের অধীনে শিশুদের প্রতি নির্যাতনের ঘটনা অবিলম্বে জানানো বাধ্যতামূলক। জরুরি সুরক্ষার জন্য ১০৯৮ চাইল্ডলাইনে যোগাযোগ করুন।",
        "gu": "પોક્સો (POCSO) એક્ટ હેઠળ બાળકો સામેના અત્યાચારની ફરિયાદ કરવી કાનૂની ફરજ છે. 24 કલાક સહાય માટે ચાઇલ્ડલાઇન 1098 ડાયલ કરો.",
        "hi": "POCSO और जुवेनाइल जस्टिस एक्ट के तहत बच्चों के खिलाफ दुर्व्यवहार की तुरंत रिपोर्ट करना अनिवार्य है। चौबीसों घंटे मदद के लिए 1098 उपलब्ध है।",
        "kn": "ಪೋಕ್ಸೊ (POCSO) ಕಾಯ್ದೆಯಡಿ ಮಕ್ಕಳಿಗೆ ರಕ್ಷಣೆ ನೀಡಲಾಗಿದ್ದು, ಯಾವುದೇ ದೌರ್ಜನ್ಯದ ವಿರುದ್ಧ 1098 ಗೆ ಕರೆ ಮಾಡಿ ತಕ್ಷಣ ನೆರವು ಪಡೆಯಬಹುದು."
    },
    "RIGHT-008": {
        "ta": "மூத்த குடிமக்கள் சட்டம் 2007-ன் கீழ், பெற்றோரைக் கவனிக்காத பிள்ளைகளிடமிருந்து ஜீவனாம்சம் பெறவும், ஏமாற்றிப் பெறப்பட்ட சொத்துப் பத்திரங்களை ரத்து செய்யவும் முழு உரிமை உண்டு. (ஹெல்ப்லைன் 14567)",
        "te": "సీనియర్ సిటిజన్స్ చట్టం 2007 కింద, తల్లిదండ్రులను పోషించని పిల్లల నుంచి భరణం పొందడానికి మరియు మోసంతో బదిలీ చేసిన ఆస్తిని రద్దు చేయడానికి ట్రిబ్యునల్ హక్కు కల్పిస్తుంది. (14567)",
        "mr": "ज्येष्ठ नागरिक कल्याण कायदा २००७ नुसार, वृद्धांना मुलांकडून पोटगी मिळवण्याचा आणि फसवणुकीने हस्तांतरित केलेली मालमत्ता परत मिळवण्याचा कायदेशीर हक्क आहे. (हेल्पलाईन १४५६७)",
        "bn": "বরিষ্ঠ নাগরিক আইন ২০০৭ অনুসারে, সন্তানরা দেখাশোনা না করলে ভরণপোষণ দাবি করার এবং হস্তান্তরিত সম্পত্তি বাতিল করার অধিকার পিতা-মাতার রয়েছে। (হেল্পলাইন ১৪৫৬৭)",
        "gu": "વરિષ્ઠ નાગરિક અધિનિયમ 2007 હેઠળ માતાપિતા ભરણપોષણ મેળવી શકે છે અને છેતરપિંડીથી ટ્રાન્સફર કરેલી મિલકત રદ કરાવી શકે છે. (હેલ્પલાઇન 14567)",
        "hi": "वरिष्ठ नागरिक अधिनियम 2007 के तहत बुजुर्ग माता-पिता बच्चों से गुजारा भत्ता मांग सकते हैं और उपेक्षा होने पर गिफ्ट की गई संपत्ति का ट्रांसफर रद्द करवा सकते हैं। (14567)",
        "kn": "ಹಿರಿಯ ನಾಗರಿಕರ ಕಾಯ್ದೆ 2007 ರ ಅಡಿಯಲ್ಲಿ, ಪೋಷಕರನ್ನು ನೋಡಿಕೊಳ್ಳದ ಮಕ್ಕಳಿಂದ ಜೀವನಾಂಶ ಪಡೆಯಲು ಮತ್ತು ಆಸ್ತಿ ವರ್ಗಾವಣೆಯನ್ನು ರದ್ದುಗೊಳಿಸಲು ಹಕ್ಕಿದೆ. (14567)"
    },
    "RIGHT-009": {
        "ta": "வேதனக் குறியீடு 2019 மற்றும் ஊதியச் சட்டத்தின்படி, ஒவ்வொரு தொழிலாளிக்கும் அரசு நிர்ணயித்த குறைந்தபட்ச ஊதியத்தைப் பெறவும், சம்பளக் குறைப்புக்கு எதிராகத் தொழிலாளர் ஆணையரிடம் முறையிடவும் உரிமை உண்டு.",
        "te": "వేతనాల కోడ్ 2019 ప్రకారం, ప్రతి కార్మికుడికి చట్టబద్ధమైన కనీస వేతనం మరియు సకాలంలో జీతం పొందే హక్కు ఉంది. వేతనాల కోత చట్టవిరుద్ధం.",
        "mr": "वेतन संहितेनुसार, कामगारांना सरकारमान्य किमान वेतन आणि वेळेवर पगार मिळण्याचा कायदेशीर अधिकार आहे. बेकायदेशीर पगार कपात करण्यास बंदी आहे.",
        "bn": "মজুরি কোড ২০১৯ অনুসারে, সমস্ত শ্রমিকের সরকার নির্ধারিত ন্যূনতম মজুরি এবং সময়মতো বেতন পাওয়ার আইনগত অধিকার রয়েছে।",
        "gu": "વેતન સંહિતા 2019 હેઠળ દરેક શ્રમિકને વૈધાનિક લઘુત્તમ વેતન મેળવવાનો હક છે. ગેરકાયદે પગાર કપાત સામે મજૂર અદાલતમાં ફરિયાદ કરી શકાય છે.",
        "hi": "वेतन संहिता (Code on Wages) के तहत हर श्रमिक को वैधानिक न्यूनतम मजदूरी और समय पर वेतन पाने का अधिकार है। अवैध वेतन कटौती पर लेबर कमिश्नर के पास शिकायत कर सकते हैं।",
        "kn": "ಕನಿಷ್ಠ ವೇತನ ಕಾಯ್ದೆಯ ಪ್ರಕಾರ, ಪ್ರತಿಯೊಬ್ಬ ಕಾರ್ಮಿಕನಿಗೆ ಸರ್ಕಾರ ನಿಗದಿಪಡಿಸಿದ ಕನಿಷ್ಠ ವೇತನವನ್ನು ಪಡೆಯುವ ಹಕ್ಕಿದೆ."
    },
    "RIGHT-010": {
        "ta": "கல்வி உரிமைச் சட்டம் 2009 பிரிவு 12(1)(c)-ன் கீழ், அனைத்து தனியார் பள்ளிகளும் நலிந்த பிரிவைச் சேர்ந்த குழந்தைகளுக்கு 25% இடங்களை முற்றிலும் இலவசமாக ஒதுக்க வேண்டும்.",
        "te": "విద్యా హక్కు చట్టం (RTE) 2009 సెక్షన్ 12(1)(c) ప్రకారం, ప్రైవేట్ పాఠశాలలు బలహీన వర్గాల పిల్లలకు 25% సీట్లను ఉచితంగా కేటాయించాలి.",
        "mr": "मोफत व सक्तीच्या शिक्षणाचा अधिकार (RTE) २००९ नुसार, खासगी शाळांमध्ये वंचित घटकांतील बालकांसाठी २५% जागा मोफत राखीव ठेवणे बंधनकारक आहे.",
        "bn": "শিক্ষা অধিকার আইন (RTE) ২০০৯-এর ধারা ১২(১)(গ) অনুসারে, সমস্ত বেসরকারি স্কুলে অর্থনৈতিকভাবে দুর্বল পরিবারের শিশুদের জন্য ২৫% আসন বিনামূল্যে সংরক্ষিত রাখতে হবে।",
        "gu": "શિક્ષણ અધિકાર અધિનિયમ (RTE) 2009 હેઠળ ખાનગી શાળાઓમાં નબળા વર્ગના બાળકો માટે 25% બેઠકો મફત શિક્ષણ માટે અનામત રાખવી ફરજિયાત છે.",
        "hi": "शिक्षा का अधिकार (RTE) कानून 2009 की धारा 12(1)(c) के तहत, सभी निजी स्कूलों को पहली कक्षा में कमजोर वर्ग के बच्चों के लिए 25% सीटें मुफ्त आरक्षित करनी होंगी।",
        "kn": "ಶಿಕ್ಷಣ ಹಕ್ಕು ಕಾಯ್ದೆ (RTE) 2009 ರ ಪ್ರಕಾರ, ಖಾಸಗಿ ಶಾಲೆಗಳಲ್ಲಿ ಬಡ ಮತ್ತು ಹಿಂದುಳಿದ ವರ್ಗಗಳ ಮಕ್ಕಳಿಗೆ ಶೇ. 25 ರಷ್ಟು ಉಚಿತ ಸೀಟುಗಳನ್ನು ಮೀಸಲಿಡುವುದು ಕಡ್ಡಾಯವಾಗಿದೆ."
    }
}

# National Legal Aid & DLSA Directory (Pan-India Coverage across States & UTs)
NATIONAL_LEGAL_AID_DIRECTORY = [
    # ---------- DELHI (NATIONAL CAPITAL TERRITORY) ----------
    {
        "id": "DL-01",
        "state": "Delhi (NCT)",
        "district": "Central Delhi (Tis Hazari Courts)",
        "office": "Delhi State Legal Services Authority (Central DLSA)",
        "address": "Room No. 287, Tis Hazari Court Complex, Delhi - 110054",
        "helpline": "011-23968052 / 15100",
        "services": "Free court advocates, pre-institution commercial mediation, Lok Adalat, victim compensation",
        "maps_query": "Tis Hazari Court Complex Delhi",
        "slsa_portal": "https://dslsa.org"
    },
    {
        "id": "DL-02",
        "state": "Delhi (NCT)",
        "district": "New Delhi (Patiala House Courts)",
        "office": "New Delhi DLSA, Patiala House",
        "address": "Patiala House Court Complex, India Gate, New Delhi - 110001",
        "helpline": "011-23072551 / 15100",
        "services": "Free legal representation, constitutional petition assistance, legal literacy clinics",
        "maps_query": "Patiala House Court Complex New Delhi",
        "slsa_portal": "https://dslsa.org"
    },
    {
        "id": "DL-03",
        "state": "Delhi (NCT)",
        "district": "South Delhi (Saket Courts)",
        "office": "South DLSA, Saket Court Complex",
        "address": "Ground Floor, Administrative Block, Saket District Court, New Delhi - 110017",
        "helpline": "011-29562451 / 15100",
        "services": "Free women legal counsel, matrimonial mediation, cybercrime legal aid",
        "maps_query": "Saket District Court Complex New Delhi",
        "slsa_portal": "https://dslsa.org"
    },
    {
        "id": "DL-04",
        "state": "Delhi (NCT)",
        "district": "East Delhi (Karkardooma Courts)",
        "office": "East DLSA, Karkardooma Court Complex",
        "address": "Karkardooma Court Complex, Vishwas Nagar, Shahdara, Delhi - 110032",
        "helpline": "011-22384721 / 15100",
        "services": "Labor dispute assistance, free defense advocate, Lok Adalat settlement",
        "maps_query": "Karkardooma Court Complex Delhi",
        "slsa_portal": "https://dslsa.org"
    },

    # ---------- MAHARASHTRA ----------
    {
        "id": "MH-01",
        "state": "Maharashtra",
        "district": "Mumbai City (Fort)",
        "office": "Mumbai City District Legal Services Authority",
        "address": "City Civil & Sessions Court Premises, Old Secretariat Building, Fort, Mumbai - 400032",
        "helpline": "022-22676066 / 15100",
        "services": "Free court representation, Bombay High Court legal aid panel, Lok Adalat arbitration",
        "maps_query": "City Civil Court Fort Mumbai",
        "slsa_portal": "https://legalservices.maharashtra.gov.in"
    },
    {
        "id": "MH-02",
        "state": "Maharashtra",
        "district": "Mumbai Suburban (Bandra)",
        "office": "Mumbai Suburban DLSA, Bandra",
        "address": "Family Court & District Court Building, Bandra-Kurla Complex (BKC), Mumbai - 400051",
        "helpline": "022-26591782 / 15100",
        "services": "Matrimonial mediation, child custody legal aid, domestic violence protection orders",
        "maps_query": "Bandra Kurla Complex District Court Mumbai",
        "slsa_portal": "https://legalservices.maharashtra.gov.in"
    },
    {
        "id": "MH-03",
        "state": "Maharashtra",
        "district": "Pune",
        "office": "District Legal Services Authority, Pune",
        "address": "Shivajinagar District and Sessions Court Complex, Pune - 411005",
        "helpline": "020-25534884 / 15100",
        "services": "Free advocate assignment, consumer court legal aid, rural taluka mobile clinics",
        "maps_query": "District Court Shivajinagar Pune",
        "slsa_portal": "https://legalservices.maharashtra.gov.in"
    },
    {
        "id": "MH-04",
        "state": "Maharashtra",
        "district": "Nagpur",
        "office": "District Legal Services Authority, Nagpur",
        "address": "District Court Complex, Civil Lines, Nagpur - 440001",
        "helpline": "0712-2565147 / 15100",
        "services": "Free legal counseling, Vidarbha agricultural legal aid, victim assistance",
        "maps_query": "District Court Civil Lines Nagpur",
        "slsa_portal": "https://legalservices.maharashtra.gov.in"
    },

    # ---------- KARNATAKA ----------
    {
        "id": "KA-01",
        "state": "Karnataka",
        "district": "Bengaluru Urban",
        "office": "District Legal Services Authority, Bengaluru Urban",
        "address": "Ground Floor, City Civil Court Complex, Opp. Mysore Bank, K.G. Road, Bengaluru - 560009",
        "helpline": "080-22111714 / 15100",
        "services": "Free court advocates, Lok Adalat settlement, victim compensation assistance",
        "maps_query": "City Civil Court Complex, KG Road Bengaluru",
        "slsa_portal": "https://kslsa.kar.nic.in"
    },
    {
        "id": "KA-02",
        "state": "Karnataka",
        "district": "Bengaluru Rural",
        "office": "District Legal Services Authority, Bengaluru Rural",
        "address": "District & Sessions Court Premises, Ring Road, Marathahalli/Yelahanka, Bengaluru",
        "helpline": "080-22111715 / 15100",
        "services": "Free advocate representation for rural litigants, taluk legal clinics",
        "maps_query": "District Court Bengaluru Rural",
        "slsa_portal": "https://kslsa.kar.nic.in"
    },
    {
        "id": "KA-03",
        "state": "Karnataka",
        "district": "Mysuru",
        "office": "District Legal Services Authority, Mysuru",
        "address": "Law Courts Building, Malalavadi, Jayanagar, Mysuru - 570014",
        "helpline": "0821-2330130 / 15100",
        "services": "Free legal counsel, women legal literacy clinics, mediation",
        "maps_query": "Law Courts Building Jayanagar Mysuru",
        "slsa_portal": "https://kslsa.kar.nic.in"
    },
    {
        "id": "KA-04",
        "state": "Karnataka",
        "district": "Belagavi",
        "office": "District Legal Services Authority, Belagavi",
        "address": "District Court Premises, Court Road, Belagavi - 590001",
        "helpline": "0831-2407223 / 15100",
        "services": "Free lawyer representation, rural dispute legal aid",
        "maps_query": "District Court Belagavi",
        "slsa_portal": "https://kslsa.kar.nic.in"
    },
    {
        "id": "KA-05",
        "state": "Karnataka",
        "district": "Dharwad / Hubballi",
        "office": "District Legal Services Authority, Dharwad",
        "address": "District Court Complex, PB Road, Dharwad - 580001",
        "helpline": "0836-2448460 / 15100",
        "services": "Free legal counseling, labor welfare legal clinics",
        "maps_query": "District Court Complex Dharwad",
        "slsa_portal": "https://kslsa.kar.nic.in"
    },
    {
        "id": "KA-06",
        "state": "Karnataka",
        "district": "Dakshina Kannada (Mangaluru)",
        "office": "District Legal Services Authority, Mangaluru",
        "address": "District Court Complex, Court Hill, Mangaluru - 575003",
        "helpline": "0824-2448111 / 15100",
        "services": "Free court counsel, coastal worker legal protection",
        "maps_query": "District Court Complex Mangaluru",
        "slsa_portal": "https://kslsa.kar.nic.in"
    },

    # ---------- TAMIL NADU ----------
    {
        "id": "TN-01",
        "state": "Tamil Nadu",
        "district": "Chennai (Madras High Court)",
        "office": "Tamil Nadu State Legal Services Authority (TNSLSA)",
        "address": "North Fort Road, High Court Campus, Chennai - 600104",
        "helpline": "044-25342834 / 15100",
        "services": "Free High Court & City Civil Court lawyers, mediation, prison legal aid clinics",
        "maps_query": "Madras High Court Complex Chennai",
        "slsa_portal": "https://tnlegalservices.tn.gov.in"
    },
    {
        "id": "TN-02",
        "state": "Tamil Nadu",
        "district": "Coimbatore",
        "office": "District Legal Services Authority, Coimbatore",
        "address": "Combined Court Buildings, Gopalapuram, Coimbatore - 641018",
        "helpline": "0422-2303533 / 15100",
        "services": "Industrial labor legal aid, consumer rights dispute resolution, Lok Adalat",
        "maps_query": "Combined Court Buildings Coimbatore",
        "slsa_portal": "https://tnlegalservices.tn.gov.in"
    },
    {
        "id": "TN-03",
        "state": "Tamil Nadu",
        "district": "Madurai",
        "office": "District Legal Services Authority, Madurai",
        "address": "District Court Complex, Melur Road, K.K. Nagar, Madurai - 625020",
        "helpline": "0452-2531090 / 15100",
        "services": "Madurai High Court Bench legal aid, agricultural worker rights, free counseling",
        "maps_query": "District Court Complex Madurai",
        "slsa_portal": "https://tnlegalservices.tn.gov.in"
    },

    # ---------- TELANGANA ----------
    {
        "id": "TG-01",
        "state": "Telangana",
        "district": "Hyderabad",
        "office": "Telangana State Legal Services Authority & Metropolitan DLSA",
        "address": "Nyaya Seva Sadan, City Civil Court Complex, Purani Haveli, Hyderabad - 500002",
        "helpline": "040-23446704 / 15100",
        "services": "Free defense lawyers, Telangana High Court legal aid committee, Lok Adalat",
        "maps_query": "City Civil Court Purani Haveli Hyderabad",
        "slsa_portal": "https://tgslsa.telangana.gov.in"
    },
    {
        "id": "TG-02",
        "state": "Telangana",
        "district": "Ranga Reddy",
        "office": "District Legal Services Authority, Ranga Reddy",
        "address": "District Court Complex, L.B. Nagar, Hyderabad - 500074",
        "helpline": "040-24032155 / 15100",
        "services": "Cybercrime legal consultation, suburban family dispute resolution",
        "maps_query": "District Court Complex LB Nagar Hyderabad",
        "slsa_portal": "https://tgslsa.telangana.gov.in"
    },

    # ---------- UTTAR PRADESH ----------
    {
        "id": "UP-01",
        "state": "Uttar Pradesh",
        "district": "Lucknow",
        "office": "UP State Legal Services Authority & DLSA Lucknow",
        "address": "District Court Complex, Kaiserbagh, Lucknow - 226001",
        "helpline": "0522-2611182 / 15100",
        "services": "Free court defense advocates, Lucknow High Court bench legal services, Lok Adalat",
        "maps_query": "District Court Kaiserbagh Lucknow",
        "slsa_portal": "https://upslsa.up.nic.in"
    },
    {
        "id": "UP-02",
        "state": "Uttar Pradesh",
        "district": "Prayagraj (Allahabad)",
        "office": "District Legal Services Authority, Prayagraj",
        "address": "District Court Compound & High Court of Judicature, Prayagraj - 211001",
        "helpline": "0532-2420140 / 15100",
        "services": "Allahabad High Court legal aid panel, civil petition support, undertrial relief",
        "maps_query": "District Court Compound Prayagraj",
        "slsa_portal": "https://upslsa.up.nic.in"
    },
    {
        "id": "UP-03",
        "state": "Uttar Pradesh",
        "district": "Gautam Buddha Nagar (Noida / Greater Noida)",
        "office": "District Legal Services Authority, GB Nagar",
        "address": "District Court Complex, Surajpur, Greater Noida - 201306",
        "helpline": "0120-2560041 / 15100",
        "services": "Consumer dispute guidance, flat-buyer legal aid, cyber harassment support",
        "maps_query": "District Court Surajpur Greater Noida",
        "slsa_portal": "https://upslsa.up.nic.in"
    },

    # ---------- WEST BENGAL ----------
    {
        "id": "WB-01",
        "state": "West Bengal",
        "district": "Kolkata",
        "office": "West Bengal State Legal Services Authority (WBSLSA)",
        "address": "City Civil Court Building, 2 & 3 Kiran Sankar Roy Road, Kolkata - 700001",
        "helpline": "033-22483892 / 15100",
        "services": "Calcutta High Court legal services, free court counsel, human rights legal clinics",
        "maps_query": "City Civil Court Kiran Sankar Roy Road Kolkata",
        "slsa_portal": "https://wbslsa.wb.gov.in"
    },
    {
        "id": "WB-02",
        "state": "West Bengal",
        "district": "North 24 Parganas (Barasat)",
        "office": "District Legal Services Authority, Barasat",
        "address": "District Court Complex, Barasat, Kolkata - 700124",
        "helpline": "033-25841280 / 15100",
        "services": "Women rights legal aid, child welfare counseling, Lok Adalat settlement",
        "maps_query": "District Court Complex Barasat Kolkata",
        "slsa_portal": "https://wbslsa.wb.gov.in"
    },

    # ---------- GUJARAT ----------
    {
        "id": "GJ-01",
        "state": "Gujarat",
        "district": "Ahmedabad",
        "office": "Gujarat State Legal Services Authority (GSLSA)",
        "address": "Old High Court Building, Mirzapur & Sola High Court Campus, Ahmedabad - 380060",
        "helpline": "079-27664966 / 15100",
        "services": "Free defense advocates, Gujarat High Court legal services committee, Lok Adalat",
        "maps_query": "Gujarat High Court Complex Sola Ahmedabad",
        "slsa_portal": "https://gslsa.gujarat.gov.in"
    },
    {
        "id": "GJ-02",
        "state": "Gujarat",
        "district": "Surat",
        "office": "District Legal Services Authority, Surat",
        "address": "District & Sessions Court, Athwalines, Surat - 395001",
        "helpline": "0261-2661500 / 15100",
        "services": "Textile & industrial labor legal aid, commercial mediation, consumer remedies",
        "maps_query": "District Court Athwalines Surat",
        "slsa_portal": "https://gslsa.gujarat.gov.in"
    },

    # ---------- KERALA ----------
    {
        "id": "KL-01",
        "state": "Kerala",
        "district": "Ernakulam (Kochi)",
        "office": "Kerala State Legal Services Authority (KeLSA)",
        "address": "Niyama Sahaya Bhavan, High Court Compound, Kochi - 682031",
        "helpline": "0484-2562919 / 15100",
        "services": "Kerala High Court legal services, coastal community legal aid, family mediation",
        "maps_query": "Kerala High Court Compound Kochi",
        "slsa_portal": "https://kelsa.nic.in"
    },
    {
        "id": "KL-02",
        "state": "Kerala",
        "district": "Thiruvananthapuram",
        "office": "District Legal Services Authority, Thiruvananthapuram",
        "address": "District Court Complex, Vanchiyoor, Thiruvananthapuram - 695035",
        "helpline": "0471-2476998 / 15100",
        "services": "Free advocate assignment, government employee grievance clinics, Lok Adalat",
        "maps_query": "District Court Vanchiyoor Thiruvananthapuram",
        "slsa_portal": "https://kelsa.nic.in"
    },

    # ---------- RAJASTHAN ----------
    {
        "id": "RJ-01",
        "state": "Rajasthan",
        "district": "Jaipur",
        "office": "Rajasthan State Legal Services Authority (RSLSA)",
        "address": "Rajasthan High Court Bench Campus, Near Collectorate, Bani Park, Jaipur - 302016",
        "helpline": "0141-2227481 / 15100",
        "services": "Free court defense lawyers, mobile legal aid vans for rural tehsils, Lok Adalat",
        "maps_query": "Rajasthan High Court Bench Bani Park Jaipur",
        "slsa_portal": "https://rlsa.gov.in"
    },
    {
        "id": "RJ-02",
        "state": "Rajasthan",
        "district": "Jodhpur",
        "office": "District Legal Services Authority, Jodhpur",
        "address": "Main Rajasthan High Court Building, Paota, Jodhpur - 342006",
        "helpline": "0291-2544268 / 15100",
        "services": "Principal High Court seat legal aid, desert region mobile justice clinics",
        "maps_query": "Rajasthan High Court Paota Jodhpur",
        "slsa_portal": "https://rlsa.gov.in"
    },

    # ---------- PUNJAB, HARYANA & CHANDIGARH ----------
    {
        "id": "PB-01",
        "state": "Punjab & Chandigarh",
        "district": "Chandigarh (UT)",
        "office": "State Legal Services Authority, UT Chandigarh",
        "address": "District Courts Complex, Sector 43, Chandigarh - 160043",
        "helpline": "0172-2742999 / 15100",
        "services": "Punjab & Haryana High Court legal aid panel, tricity citizen legal advice",
        "maps_query": "District Courts Complex Sector 43 Chandigarh",
        "slsa_portal": "https://chdslsa.gov.in"
    },
    {
        "id": "HR-01",
        "state": "Haryana",
        "district": "Gurugram",
        "office": "District Legal Services Authority, Gurugram",
        "address": "District Court Complex, Near Rajiv Chowk, Sector 15, Gurugram - 122001",
        "helpline": "0124-2221501 / 15100",
        "services": "Corporate workforce grievance aid, cybercrime victim legal assistance, Lok Adalat",
        "maps_query": "District Court Sector 15 Gurugram",
        "slsa_portal": "https://hslsa.gov.in"
    },

    # ---------- BIHAR ----------
    {
        "id": "BR-01",
        "state": "Bihar",
        "district": "Patna",
        "office": "Bihar State Legal Services Authority (BSLSA)",
        "address": "Bar Council Bhawan, Patna High Court Campus, Patna - 800001",
        "helpline": "0612-2508581 / 15100",
        "services": "Patna High Court legal aid, marginalized farmer legal support, Lok Adalat mediation",
        "maps_query": "Patna High Court Campus Patna",
        "slsa_portal": "https://bslsa.bih.nic.in"
    },

    # ---------- MADHYA PRADESH ----------
    {
        "id": "MP-01",
        "state": "Madhya Pradesh",
        "district": "Bhopal",
        "office": "District Legal Services Authority, Bhopal",
        "address": "District Court Complex, Zone-I, M.P. Nagar, Bhopal - 462011",
        "helpline": "0755-2550183 / 15100",
        "services": "Free panel advocates, disaster relief victim legal aid, family dispute settlement",
        "maps_query": "District Court MP Nagar Bhopal",
        "slsa_portal": "https://mpslsa.gov.in"
    },

    # ---------- ANDHRA PRADESH ----------
    {
        "id": "AP-01",
        "state": "Andhra Pradesh",
        "district": "Visakhapatnam",
        "office": "District Legal Services Authority, Visakhapatnam",
        "address": "District Court Complex, Suryabagh, Visakhapatnam - 530002",
        "helpline": "0891-2563344 / 15100",
        "services": "Free coastal community legal support, Lok Adalat arbitration, women legal clinics",
        "maps_query": "District Court Suryabagh Visakhapatnam",
        "slsa_portal": "https://apslsa.ap.nic.in"
    },

    # ---------- ODISHA ----------
    {
        "id": "OD-01",
        "state": "Odisha",
        "district": "Cuttack (Orissa High Court)",
        "office": "Odisha State Legal Services Authority (OSLSA)",
        "address": "Near Orissa High Court, Cantonment Road, Cuttack - 753001",
        "helpline": "0671-2304389 / 15100",
        "services": "Orissa High Court legal aid, tribal rights protection clinics, disaster victim aid",
        "maps_query": "Orissa High Court Cantonment Road Cuttack",
        "slsa_portal": "https://oslsa.odisha.gov.in"
    },

    # ---------- ASSAM & NORTH EAST ----------
    {
        "id": "AS-01",
        "state": "Assam & North East",
        "district": "Kamrup Metropolitan (Guwahati)",
        "office": "Assam State Legal Services Authority (ASLSA)",
        "address": "Gauhati High Court Complex, MG Road, Guwahati - 781001",
        "helpline": "0361-2601843 / 15100",
        "services": "Gauhati High Court legal services (Assam, Nagaland, Mizoram, Arunachal Pradesh)",
        "maps_query": "Gauhati High Court MG Road Guwahati",
        "slsa_portal": "https://aslsa.assam.gov.in"
    },

    # ---------- JAMMU & KASHMIR / LADAKH ----------
    {
        "id": "JK-01",
        "state": "Jammu & Kashmir",
        "district": "Srinagar",
        "office": "J&K Legal Services Authority, Srinagar",
        "address": "District Court Complex, Mominabad, Batamaloo, Srinagar - 190010",
        "helpline": "0194-2490133 / 15100",
        "services": "High Court legal aid, remote hilly region legal awareness, Lok Adalat",
        "maps_query": "District Court Complex Mominabad Srinagar",
        "slsa_portal": "https://jkslsa.gov.in"
    }
]

# Backward compatibility alias
KARNATAKA_DLSA_LOCATIONS = [d for d in NATIONAL_LEGAL_AID_DIRECTORY if d["state"] == "Karnataka"]
PAN_INDIA_STATES = sorted(list({d["state"] for d in NATIONAL_LEGAL_AID_DIRECTORY}))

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


_TOKEN_NORM = {
    "arrested": "arrest", "arresting": "arrest", "arrests": "arrest",
    "rights": "right", "wages": "wage", "salaries": "salary",
    "complaints": "complaint", "complained": "complaint",
    "harassed": "harass", "harassing": "harass", "harassment": "harass",
    "frauds": "fraud", "fraudulent": "fraud",
    "scams": "scam", "scammed": "scam", "scamming": "scam",
    "women": "woman", "consumers": "consumer", "lawyers": "lawyer",
    "policeman": "police", "policemen": "police", "cybercrime": "cyber",
    "evicted": "evict", "eviction": "evict", "cheated": "cheat",
}


def _tokenize(text: str) -> set:
    """Extract cleaned normalized lowercase meaningful word tokens (ASCII + Indic scripts)."""
    tokens = re.findall(r"[^\W_]+", text.lower())
    stopwords = {
        "a", "an", "the", "in", "on", "of", "and", "or", "is", "are", "am", "was", "were",
        "to", "for", "what", "how", "when", "where", "why", "who", "whom", "which",
        "can", "could", "would", "should", "shall", "will", "may", "might", "must",
        "do", "does", "did", "done", "has", "have", "had", "been", "being",
        "i", "me", "my", "mine", "we", "our", "you", "your", "yours", "they", "them", "their",
        "under", "without", "within", "before", "after", "during", "against", "between",
        "indian", "india", "get", "tell", "give", "say", "said", "ask", "asking",
        "about", "with", "there", "here", "this", "that", "these", "those", "into", "from",
        "then", "than", "only", "just", "now", "more", "some", "any", "all", "very", "also",
        "hi", "hello", "hey", "namaste", "please", "want", "need", "know", "like", "help",
        "step", "steps", "first", "second", "third", "explain", "detail", "details",
        "happened", "happening", "someone", "friend", "person", "people", "section", "act", "article",
        "hai", "hain", "mein", "me", "ke", "ka", "ki", "ko", "se", "par",
        "है", "हैं", "में", "के", "का", "की", "को", "से", "पर", "और", "या",
        "क्या", "मेरा", "मेरे", "मेरी", "कैसे", "करूं", "करें", "अगर", "तो",
        "नहीं", "एक", "यह", "वह", "हो", "जाए", "जाएं", "कर",
    }
    out = set()
    for t in tokens:
        t = _TOKEN_NORM.get(t, t)
        if len(t) >= 2 and t not in stopwords:
            out.add(t)
    return out


def search_knowledge_base(
    query: str,
    records: Optional[List[Dict]] = None,
    category_filter: Optional[str] = None,
    threshold: float = 0.42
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
        localized_text = " ".join(LOCALIZED_SUMMARIES.get(item.get("id", ""), {}).values())

        tag_tokens = _tokenize(tags)
        tag_overlap = query_tokens.intersection(tag_tokens)

        all_item_text = f"{topic} {title} {summary} {key_points} {tags} {localized_text}"
        item_tokens = _tokenize(all_item_text)
        overlap_count = len(query_tokens.intersection(item_tokens))
        if overlap_count == 0:
            continue
        token_score = overlap_count / len(query_tokens)

        if not tag_overlap:
            tag_bonus = 0.0
        elif (len(query_tokens) <= 3 and token_score >= 0.45) or len(tag_overlap) >= 2 or token_score >= 0.35:
            tag_bonus = 0.32
        else:
            tag_bonus = 0.10

        title_sim = SequenceMatcher(None, query.lower(), title.lower()).ratio()
        topic_sim = SequenceMatcher(None, query.lower(), topic.lower()).ratio()

        combined_score = (token_score * 0.52) + (max(title_sim, topic_sim) * 0.22) + tag_bonus

        if combined_score > best_score:
            best_score = combined_score
            best_record = item

    if best_score >= threshold and best_record:
        return best_record, min(best_score, 1.0)
    return None


LANG_CODE_MAP = {
    "Kannada (ಕನ್ನಡ)": "kn",
    "Hindi (हिंदी)": "hi",
    "Tamil (தமிழ்)": "ta",
    "Telugu (తెలుగు)": "te",
    "Marathi (मराठी)": "mr",
    "Bengali (বাংলা)": "bn",
    "Gujarati (ગુજરાતી)": "gu",
    "English": "en",
}

SPEECH_LOCALE_MAP = {
    "en": "en-IN",
    "hi": "hi-IN",
    "kn": "kn-IN",
    "ta": "ta-IN",
    "te": "te-IN",
    "mr": "mr-IN",
    "bn": "bn-IN",
    "gu": "gu-IN",
}


def get_lang_code(language: str) -> str:
    """Resolve display language label (e.g. 'Hindi (हिंदी)' or 'Hindi') to ISO code."""
    if not language:
        return "en"
    if language in LANG_CODE_MAP:
        return LANG_CODE_MAP[language]
    low = language.lower().strip()
    for label, code in LANG_CODE_MAP.items():
        if low == code or low in label.lower():
            return code
    return "en"


_CITY_ALIASES = {
    "bangalore": "bengaluru",
    "bombay": "mumbai",
    "calcutta": "kolkata",
    "madras": "chennai",
    "trivandrum": "thiruvananthapuram",
    "cochin": "kochi",
    "allahabad": "prayagraj",
    "gurgaon": "gurugram",
    "mangalore": "mangaluru",
    "mysore": "mysuru",
    "belgaum": "belagavi",
    "gauhati": "guwahati",
}

_DLSA_NON_PLACE_WORDS = {
    "state", "district", "court", "courts", "complex", "building", "high", "bench",
    "campus", "road", "sector", "block", "ut", "nct", "metropolitan", "suburban",
    "city", "urban", "rural", "central", "south", "east", "west", "north", "new",
    "old", "near", "opp", "compound", "premises", "legal", "services", "authority",
    "dlsa", "slsa", "nalsa", "office", "center", "centre", "clinic",
}


def _normalize_place_tokens(tokens: set) -> set:
    """Expand common Indian city spelling aliases for DLSA matching."""
    expanded = set(tokens)
    for tok in list(tokens):
        if tok in _CITY_ALIASES:
            expanded.add(_CITY_ALIASES[tok])
    return expanded


def _match_dlsa_directory(query_tokens: set) -> Optional[Dict]:
    """Find best matching DLSA legal aid center strictly by place/state tokens."""
    if not query_tokens:
        return None
    norm_tokens = _normalize_place_tokens(query_tokens)
    best, best_score = None, 0
    for entry in NATIONAL_LEGAL_AID_DIRECTORY:
        district_tokens = _tokenize(entry.get("district", "")) - _DLSA_NON_PLACE_WORDS
        state_tokens = _tokenize(entry.get("state", "")) - _DLSA_NON_PLACE_WORDS
        sub_tokens = (_tokenize(f"{entry.get('district', '')} {entry.get('address', '')}") & {
            "central", "south", "east", "west", "north", "new", "urban", "rural", "suburban", "fort", "bandra", "saket"
        })

        district_hits = len(norm_tokens.intersection(district_tokens))
        state_hits = len(norm_tokens.intersection(state_tokens))
        if district_hits == 0 and state_hits == 0:
            continue

        score = (district_hits * 10) + (state_hits * 4) + len(norm_tokens.intersection(sub_tokens))
        if score > best_score:
            best_score = score
            best = entry
    return best if best_score >= 4 else None


def _match_myths_or_quiz(query: str, query_tokens: set) -> Optional[Dict]:
    """Fallback semantic/token lookup across verified Myths and Quiz statutory items."""
    if len(query_tokens) < 2:
        return None
    best_item, best_score, kind = None, 0.0, None
    for m in MYTHS_DATA:
        toks = _tokenize(f"{m['category']} {m['myth']} {m['reality']} {m['statute']}")
        score = len(query_tokens.intersection(toks)) / len(query_tokens) if query_tokens else 0.0
        if score > best_score:
            best_item, best_score, kind = m, score, "myth"
    for q in QUIZ_QUESTIONS:
        correct_opt = q["options"][q["correct"]]
        toks = _tokenize(f"{q['question']} {correct_opt} {q['explanation']} {q['legal_basis']}")
        score = len(query_tokens.intersection(toks)) / len(query_tokens) if query_tokens else 0.0
        if score > best_score:
            best_item, best_score, kind = q, score, "quiz"
    if best_score >= 0.58 and best_item:
        return {"kind": kind, "item": best_item, "score": min(best_score, 1.0)}
    return None


_OUT_OF_SCOPE_MARKERS = {
    "spaceship", "mars", "moon", "galaxy", "weather", "temperature", "forecast",
    "rain", "cricket", "ipl", "recipe", "cooking", "horoscope", "astrology",
    "bitcoin", "crypto", "movie", "lottery", "fake", "xyz", "999", "fiction",
}

_LEGAL_DOMAIN_TOKENS = {
    "police", "arrest", "fir", "bail", "warrant", "custody", "remand", "498a", "138",
    "right", "law", "legal", "lawyer", "advocate", "court", "judge",
    "magistrate", "tribunal", "complaint", "harass", "threat", "threaten",
    "salary", "wage", "pf", "epf", "employer", "fired", "termination",
    "labour", "labor", "tenant", "landlord", "evict", "rent", "deposit",
    "property", "land", "encroach", "encroaching", "neighbor", "neighbour",
    "rti", "information", "fraud", "scam", "upi", "otp", "bank", "cyber",
    "cheque", "consumer", "refund", "defective", "warranty", "domestic",
    "violence", "dowry", "maintenance", "alimony", "divorce", "child",
    "pocso", "ragging", "pension", "ration", "aadhaar", "passport",
    "traffic", "challan", "accident", "insurance", "fine", "license",
    "dlsa", "nalsa", "nhrc", "slsa", "constitution", "bns", "bnss", "bsa",
    "ipc", "crpc", "phone", "seize", "seized", "bribe", "corruption",
    "अधिकार", "पुलिस", "गिरफ्तारी", "शिकायत", "धोखाधड़ी", "वेतन", "किराया", "कानून",
    "ಹಕ್ಕು", "ಪೊಲೀಸ್", "ದೂರು", "ವಂಚನೆ", "ಕಾನೂನು", "உரிமை", "காவல்", "హక్కు", "పోలీస్",
}


def is_explicit_out_of_scope(query: str) -> bool:
    """Detect clearly non-legal / fabricated queries such as weather, spaceships, or fake cases."""
    raw_tokens = set(re.findall(r"[^\W_]+", query.lower()))
    return bool(raw_tokens.intersection(_OUT_OF_SCOPE_MARKERS))


def is_legal_civic_query(query: str) -> bool:
    """Return True when query appears to be a genuine citizen/legal issue rather than non-legal/fake noise."""
    if is_explicit_out_of_scope(query):
        return False
    q_tokens = _tokenize(query)
    if not q_tokens:
        return False
    return bool(q_tokens.intersection(_LEGAL_DOMAIN_TOKENS))


def retrieve_verified_context(
    query: str,
    category_filter: Optional[str] = None,
    language: str = "English",
) -> Dict:
    """
    Unified statutory RAG retriever for Voice-to-Voice SLM and serverless fallback.
    Combines knowledge base records, DLSA locations, myths, and quiz scenarios.
    """
    lang_code = get_lang_code(language)
    speech_locale = SPEECH_LOCALE_MAP.get(lang_code, "en-IN")
    query_tokens = _tokenize(query)

    # 1. Explicit DLSA location lookup when city/state + legal aid clinic/office intent is asked
    if query_tokens.intersection({
        "dlsa", "slsa", "nalsa", "aid", "clinic", "office", "center", "centre",
        "address", "location", "helpline", "advocate", "lawyer", "counsel", "lok", "adalat", "free"
    }):
        dlsa = _match_dlsa_directory(query_tokens)
        if dlsa:
            ctx = (
                f"Office: {dlsa['office']}\n"
                f"Location: {dlsa['district']}, {dlsa['state']}\n"
                f"Address: {dlsa['address']}\n"
                f"Helpline: {dlsa['helpline']}\n"
                f"Services: {dlsa['services']}\n"
                f"Portal: {dlsa['slsa_portal']}"
            )
            fallback = (
                f"In {dlsa['district']}, {dlsa['state']}, you can visit {dlsa['office']} at {dlsa['address']}. "
                f"Their helpline is {dlsa['helpline']} for {dlsa['services'].lower()}."
            )
            return {
                "matched": True,
                "status": "verified",
                "matched_topic": f"DLSA Legal Aid — {dlsa['district']}",
                "legal_basis": "Legal Services Authorities Act, 1987 (Section 12)",
                "helpline": dlsa["helpline"],
                "source": {"name": dlsa["office"], "url": dlsa["slsa_portal"]},
                "context_text": ctx,
                "fallback_speech": fallback,
                "speech_locale": speech_locale,
                "lang_code": lang_code,
            }

    # 2. Primary verified knowledge base search
    resp = generate_response(query, category_filter=category_filter, language=language)
    if resp.get("status") == "verified":
        ctx = (
            f"Title: {resp['title']}\n"
            f"Legal Basis: {resp['legal_basis']}\n"
            f"Summary ({language}): {resp['simple_explanation']}\n"
            f"Key Rights: {'; '.join(resp.get('key_rights', []))}\n"
            f"Next Steps: {'; '.join(resp.get('practical_next_steps', []))}\n"
            f"Helpline: {resp.get('helpline', '15100')}"
        )
        steps = resp.get("practical_next_steps", [])
        next_step = steps[0] if steps else "Call NALSA toll-free helpline 15100."
        fallback = (
            f"{resp['simple_explanation']} "
            f"Under {resp['legal_basis']}. "
            f"Next step: {next_step} "
            f"Official helpline: {resp.get('helpline', '15100')}."
        )
        return {
            "matched": True,
            "status": "verified",
            "matched_topic": resp["matched_topic"],
            "legal_basis": resp["legal_basis"],
            "helpline": resp.get("helpline", "15100"),
            "source": resp.get("source"),
            "context_text": ctx,
            "fallback_speech": fallback,
            "speech_locale": speech_locale,
            "lang_code": lang_code,
        }

    # 3. Secondary check across verified Myths & Constitutional Quiz scenarios
    extra = _match_myths_or_quiz(query, query_tokens)
    if extra:
        item = extra["item"]
        if extra["kind"] == "myth":
            ctx = (
                f"Statutory Clarification: {item['reality']}\n"
                f"Legal Basis: {item['statute']}\n"
                f"Official Helpline: 15100 (NALSA Free Legal Aid) / 112 (Emergency)\n"
                f"Source: {item['source']} ({item['source_url']})"
            )
            fallback = f"{item['reality']} Verified under {item['statute']}. Official helpline: 15100."
            return {
                "matched": True,
                "status": "verified",
                "matched_topic": item["category"],
                "legal_basis": item["statute"],
                "helpline": "15100",
                "source": {"name": item["source"], "url": item["source_url"]},
                "context_text": ctx,
                "fallback_speech": fallback,
                "speech_locale": speech_locale,
                "lang_code": lang_code,
            }
        else:
            correct_opt = item["options"][item["correct"]]
            ctx = (
                f"Scenario Answer: {correct_opt}\n"
                f"Explanation: {item['explanation']}\n"
                f"Legal Basis: {item['legal_basis']}\n"
                f"Official Helpline: 15100 (NALSA Free Legal Aid) / 112 (Emergency)"
            )
            fallback = f"{correct_opt}. {item['explanation']} Statutory reference: {item['legal_basis']}."
            return {
                "matched": True,
                "status": "verified",
                "matched_topic": "Constitutional & Statutory Protection",
                "legal_basis": item["legal_basis"],
                "helpline": "15100",
                "source": {"name": "India Code & NALSA", "url": "https://nalsa.gov.in"},
                "context_text": ctx,
                "fallback_speech": fallback,
                "speech_locale": speech_locale,
                "lang_code": lang_code,
            }

    # 4. General Indian civic-legal inquiry or conversational greeting/follow-up vs strict refusal
    out_of_scope = is_explicit_out_of_scope(query)
    general_legal = is_legal_civic_query(query)
    raw_low = set(re.findall(r"[^\W_]+", query.lower()))
    is_conversational = (not out_of_scope) and bool(
        general_legal
        or raw_low.intersection({"hi", "hello", "hey", "namaste", "who", "more", "explain", "document", "documents", "next", "cost", "fee", "fees", "long", "hindi", "kannada", "tamil", "telugu"})
    )
    if general_legal or is_conversational:
        return {
            "matched": False,
            "general_legal": bool(general_legal),
            "conversational": True,
            "status": "verified" if general_legal else "conversational",
            "matched_topic": "Indian Citizen Statutory Guidance" if general_legal else "Adhikar Saathi Assistant",
            "legal_basis": "Constitution of India & Statutory Acts (India Code / NALSA)",
            "helpline": "15100 (National Legal Aid) / 112",
            "source": {"name": "NALSA National Legal Services Authority", "url": "https://nalsa.gov.in"},
            "context_text": "",
            "fallback_speech": (
                "For this Indian civic-legal situation, preserve written/digital evidence and immediately "
                "contact NALSA toll-free legal aid at 15100 or your nearest District Legal Services Authority for a free advocate."
                if general_legal else
                "Namaste! I am Adhikar Saathi. Ask me any question about your Indian legal rights, arrest protections, UPI cyber fraud (1930), wages, women's safety (181), or free legal aid (15100)."
            ),
            "speech_locale": speech_locale,
            "lang_code": lang_code,
        }

    # 5. Unverified / Out-of-scope guardrail
    return {
        "matched": False,
        "general_legal": False,
        "conversational": False,
        "status": "unverified",
        "matched_topic": None,
        "legal_basis": "NALSA 24x7 Legal Aid Protocol",
        "helpline": "15100",
        "source": {"name": "NALSA National Legal Services Authority", "url": "https://nalsa.gov.in"},
        "context_text": "",
        "fallback_speech": (
            "I could not find a verified statute matching that exact question. "
            "To prevent legal misinformation, I do not guess unverified law. "
            "Please call the free NALSA 24x7 helpline at 15100 or visit your nearest District Legal Services Authority."
        ),
        "speech_locale": speech_locale,
        "lang_code": lang_code,
    }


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
    lang_code = get_lang_code(language)
    rec_id = record.get("id")
    loc_entry = LOCALIZED_SUMMARIES.get(rec_id, {})

    if lang_code in loc_entry:
        explanation = loc_entry[lang_code]
    elif lang_code == "kn" and record.get("summary_kn"):
        explanation = record.get("summary_kn")
    elif lang_code == "hi" and record.get("summary_hi"):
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
