# Adhikar Saathi (अधिकार साथी)
### *“Know your rights. Find your next step.”*

**Project Title:** Know Your Rights: An AI-Powered Human Rights & Legal Support Guide  
**Department:** Electronics and Communication Engineering, Semester III  
**Institution:** RV Institute of Technology and Management (RVITM), Bengaluru  

---

## 👥 Project Team & Guide
- **Students:**
  - Sachin Nagaraj Mevundi (1RF25EC054)
  - Mohammed Suhail (1RF25EC037)
  - Shreedhar Jambagi (1RF25EC059)
  - Samyam Vinay B (1RF25EC056)
- **Project Guide:** Dr. Divyashree M, Assistant Professor, Department of ECE

---

## 🎯 Project Goal
To help citizens and community members understand basic human rights in plain language, access official verified sources, and find actionable next steps or human legal support (such as NALSA/DLSA helplines), avoiding AI hallucinations.

---

## 📊 Community Survey Findings (48 Responses)
The project direction is informed directly by 48 community responses gathered via Google Forms:

| Survey Question / Topic | Result Breakdown |
| :--- | :--- |
| **Where to find reliable basic-rights info?** | 43.8% Know where to find; 31.3% Do not know; 25% Unsure |
| **Where to go for legal help?** | 35.4% Know where to go; 39.6% Do not know; 25% Unsure |
| **Main barriers experienced** *(Multiple selections)* | • Unsure which sources to trust: **54.2%** (26 respondents)<br>• Hard to understand: **50.0%** (24 respondents)<br>• Unfamiliar language: **33.3%** (16 respondents)<br>• Don’t know where to get help: **25.0%** (12 respondents) |
| **Preferred format** *(Multiple selections)* | • Short text: **50.0%** (24 respondents)<br>• Video: **43.8%** (21 respondents)<br>• In-person help: **29.2%** (14 respondents)<br>• Audio: **20.8%** (10 respondents) |
| **Would a simple guide with practical steps & trusted local contacts be useful?** | **87.5% Yes** (42 respondents); 10.4% Unsure (5 respondents); 2.1% No (1 respondent) |

---

## 🔄 Proposed System Flowchart

```mermaid
flowchart TD
    A([User asks question in simple language]) --> B[Input Processing & Keyword / Semantic Search]
    B --> C[(Verified Knowledge Base\nTeam Curated: NALSA, India Code, NHRC)]
    C --> D{Is a reliable match found?}
    
    D -- Yes: Confidence Met --> E[Format Simple Response]
    E --> F[Show Verified Summary + Legal Basis]
    F --> G[Provide Official Source Link]
    G --> H[Suggest Practical Next Steps / DLSA Office]
    
    D -- No / Unsure: Low Confidence --> I[Safe Fallback Mode: No Guessing]
    I --> J[Inform User: Not in Verified Dataset]
    J --> K[Guide to Official Human Support\nNALSA Helpline 15100 / DLSA Office]
```

---

## 📁 Repository Structure (Current Prototype)
```text
adhikar-saathi/
│
├── PROJECT_OVERVIEW.md               # Context, survey data & presentation notes
├── adhikar_core.py                  # Working prototype retrieval & fallback engine
└── data/
    └── starter_rights_dataset.json  # 3 verified sample records (NALSA, Arrest Rights, RTI)
```
