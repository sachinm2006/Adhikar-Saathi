# ⚖️ Adhikar Saathi (अधिकार साथी)
### *“Know your rights. Find your next step.”*

**Project Title:** Know Your Rights: An AI-Powered Human Rights & Legal Support Guide  
**Department:** Electronics and Communication Engineering (ECE), Semester III  
**Institution:** RV Institute of Technology and Management (RVITM), Bengaluru  

---

## 🎯 What is Adhikar Saathi?

**Adhikar Saathi** is an AI-guided civic assistance platform designed to bridge the gap between complex legal language and everyday citizens. 

Rather than allowing an unconstrained AI model to guess legal advice (which leads to dangerous hallucinations), Adhikar Saathi implements a **Verified Retrieval-Augmented Generation (RAG)** approach:
1. Matches citizen questions against a **team-verified, official statutory database** (India Code, NALSA, NHRC).
2. Translates legal provisions into **simple, actionable language**.
3. Directs citizens to **concrete next steps** and **official helplines**.
4. Activates a **strict anti-hallucination guardrail**: if an answer cannot be verified, it explicitly informs the user and guides them to official human legal aid instead of guessing.

---

## 📊 Grounded in Community Survey Data (48 Responses)

Our application design directly addresses problems identified in our 48-respondent Google Form community survey:
* **54.2%** were unsure which legal sources to trust $\rightarrow$ *Strict official citations (NALSA, NHRC, India Code).*
* **50.0%** found legal language hard to understand $\rightarrow$ *Plain-English summaries and checklists.*
* **33.3%** faced language barriers $\rightarrow$ *Trilingual support (English, Kannada, Hindi).*
* **87.5%** affirmed that a simple guide with trusted contacts would be useful.

---

## 🔄 System Architecture Flow

```mermaid
flowchart TD
    A([Citizen asks question in simple words]) --> B[Keyword & Semantic Matcher]
    B --> C[(Verified Knowledge Base\nNALSA, India Code, NHRC)]
    C --> D{Is reliable match found?}
    
    D -- Yes (Confidence >= 35%) --> E[Format Simple Response]
    E --> F[Plain-Language Explanation\nEnglish / Kannada / Hindi]
    F --> G[Key Rights Checklist]
    G --> H[Practical Next Steps & Helplines]
    H --> I[Official Statutory Source Link]
    
    D -- No / Low Confidence --> J[Anti-Hallucination Safe Fallback]
    J --> K[Inform User: Topic unverified — No guessing]
    K --> L[Guide to NALSA Helpline 15100 / DLSA Office / 112]
```

---

## 📚 Verified Knowledge Base (10 Topics)

1. **Free Legal Aid** (Article 39A / NALSA Helpline `15100`)
2. **Arrest & Police Custody Protections** (24-hour Magistrate production, D.K. Basu guidelines, BNSS/CrPC)
3. **Right to Information (RTI)** (RTI Act 2005, 30-day response limit)
4. **Women’s Safety & Domestic Violence** (PWDVA 2005, Helpline `181`, Zero FIR)
5. **Consumer Rights & Refunds** (Consumer Protection Act 2019, Helpline `1915`, e-Daakhil)
6. **Financial Cyber Fraud & Online Harassment** (IT Act, Golden Hour Helpline `1930`)
7. **Child Protection & POCSO** (POCSO Act, Childline `1098`)
8. **Senior Citizens’ Maintenance & Dignity** (Maintenance Tribunal, Elderline `14567`)
9. **Workers’ Minimum Wages & Overtime** (Code on Wages, Labor Commissioner)
10. **Right to Education (RTE)** (Article 21A, 25% quota in private schools)

---

## 🚀 How to Run the App Locally

### 1. Clone the repository
```bash
git clone https://github.com/sachinm2006/Adhikar-Saathi.git
cd Adhikar-Saathi
```

### 2. Install requirements
```bash
pip install -r requirements.txt
```

### 3. Launch the Web App
**Option A: Web App (Flask / Vercel Entrypoint)**
```bash
python app.py
```
*(Open http://localhost:5000 in your browser)*

**Option B: Streamlit Dashboard UI**
```bash
streamlit run streamlit_app.py
```
*(Or double-click `run_app.bat` on Windows)*

---

## 📁 Repository Structure

```text
Adhikar-Saathi/
│
├── app.py                         # Flask Web App & Vercel WSGI entrypoint
├── templates/
│   └── index.html                 # Responsive web UI (Bootstrap 5, multi-tab, AJAX)
├── streamlit_app.py               # Streamlit interactive dashboard
├── adhikar_core.py                # Core retrieval, matching, and fallback engine
├── vercel.json                    # Vercel deployment configuration
├── requirements.txt               # Dependencies (flask, pandas, streamlit)
├── run_app.bat                    # One-click Windows launcher
├── README.md                      # Project documentation & GitHub overview
├── BLUEPRINT.md                   # Comprehensive project blueprint & design doc
├── PROJECT_OVERVIEW.md            # Community survey analysis & methodology
└── data/
    ├── rights_knowledge_base.json # 10 verified statutory records with Kannada/Hindi
    └── starter_rights_dataset.json# Initial 3-record starter dataset
```

---

## ⚖️ Official Disclaimer

Adhikar Saathi is an educational civic literacy platform developed for the RVITM Semester III Community Project. The information provided is curated from official statutory repositories (India Code, NALSA, NHRC) to build legal awareness. It does not constitute formal legal counsel. For court representation, citizens should contact their local District Legal Services Authority (DLSA) or call the NALSA toll-free helpline at **15100**.
