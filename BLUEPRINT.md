# Project Blueprint: Adhikar Saathi (अधिकार साथी)
### *“Know your rights. Find your next step.”*

**Project Title:** Know Your Rights: An AI-Powered Human Rights & Legal Support Guide  
**Academic Context:** Community Project Presentation, Semester III  
**Department:** Electronics and Communication Engineering (ECE)  
**Institution:** RV Institute of Technology and Management (RVITM), Bengaluru  

---

## 👥 Project Team & Mentorship

| Role | Name | USN / Designation |
| :--- | :--- | :--- |
| **Student** | Sachin Nagaraj Mevundi | 1RF25EC054 |
| **Student** | Mohammed Suhail | 1RF25EC037 |
| **Student** | Shreedhar Jambagi | 1RF25EC059 |
| **Student** | Samyam Vinay B | 1RF25EC056 |
| **Faculty Guide** | Dr. Divyashree M | Assistant Professor, Dept. of ECE, RVITM |

---

## 1. Executive Summary & Core Objective

**Adhikar Saathi** is an AI-guided civic assistance platform designed to bridge the gap between complex legal language and everyday citizens. Instead of letting an AI freely generate legal claims (which risks harmful hallucinations), Adhikar Saathi employs a **Curated Retrieval-Augmented Generation (RAG)** approach:
1. It matches citizen questions strictly against a **team-verified, official knowledge base** (India Code, NALSA, NHRC).
2. It translates complex legal rights into **clear, simple English**.
3. It always provides the **official citation** and a **practical next step** (e.g., helpline numbers, local Legal Services Authority).
4. If a question is outside the verified dataset, the system **never guesses**; it safely redirects the user to official human legal aid.

---

## 2. Evidence Base: Community Survey Analysis

The architecture and focus of Adhikar Saathi are directly justified by **48 Google Form survey responses** collected by the team:

```mermaid
pie title Main Barriers Reported by Community (48 Responses)
    "Unsure which sources to trust (54.2%)" : 26
    "Legal language hard to understand (50.0%)" : 24
    "Unfamiliar language (33.3%)" : 16
    "Don't know where to get help (25.0%)" : 12
```

### Survey Data Summary
* **Awareness of reliable sources:** 43.8% knew where to find reliable information; 31.3% did not; 25% were unsure.
* **Knowledge of legal aid access:** 35.4% knew where to go; 39.6% did not; 25% were unsure.
* **Top barriers:**
  1. Unsure which sources to trust: **54.2%** (26 respondents)
  2. Hard to understand: **50.0%** (24 respondents)
  3. Unfamiliar language: **33.3%** (16 respondents)
  4. Don't know where to get help: **25.0%** (12 respondents)
* **Preferred delivery formats:** Short text: **50.0%** (24), Video: **43.8%** (21), In-person help: **29.2%** (14), Audio: **20.8%** (10) *(Multiple selections allowed)*.
* **Validation of need:** **87.5% (42 people)** explicitly agreed that a simple guide with practical steps and trusted local support contacts would be useful (10.4% unsure, 2.1% no).

---

## 3. High-Level System Architecture

```mermaid
flowchart TD
    subgraph ClientLayer ["1. User Interface Layer (Proposed)"]
        UI["Web / Mobile Chat UI\n(Simple Question Box + Quick Topic Chips)"]
    end

    subgraph CoreEngine ["2. Processing & Retrieval Engine (Prototype Built)"]
        Tokenizer["Query Normalizer & Keyword Extractor\n(adhikar_core.py)"]
        Matcher["Confidence Scorer & Semantic Overlap Matcher"]
    end

    subgraph KnowledgeBase ["3. Verified Knowledge Base (Initial 3 Records Built)"]
        DB[("starter_rights_dataset.json\nCurated Official Records\n- NALSA Legal Aid\n- BNSS/CrPC Arrest Rights\n- RTI Act 2005")]
    end

    subgraph DecisionLayer ["4. Decision & Safety Guard"]
        Check{"Confidence >= 0.50?"}
        Fallback["Safe Fallback Engine\n'Not verified yet — No guessing'\n+ National Helpline 15100"]
    end

    subgraph OutputLayer ["5. Response Synthesis Layer"]
        Synthesizer["AI Response Formatter\n(Gemini API / Structured Template)"]
        Output["User Output:\n1. Simple Explanation\n2. Key Rights Checklist\n3. Actionable Next Step\n4. Official Source URL & Verification Date"]
    end

    UI --> Tokenizer
    Tokenizer --> Matcher
    Matcher <--> DB
    Matcher --> Check
    Check -- Yes --> Synthesizer
    Check -- No --> Fallback
    Synthesizer --> Output
    Fallback --> Output
```

---

## 4. End-to-End Query & Fallback Logic

```mermaid
sequenceDiagram
    autonumber
    actor User as Citizen / User
    participant App as Adhikar Saathi Engine
    participant KB as Verified Knowledge Base
    participant Help as Human Legal Support / Helplines

    User->>App: Submits question ("What if police arrest me?")
    App->>KB: Search verified records (Keywords + Semantics)
    alt High Confidence Match Found
        KB-->>App: Return record (RIGHT-002: Arrest Rights)
        App->>User: 1. Plain English explanation<br/>2. 24-hr magistrate rule & arrest memo<br/>3. Official source: NHRC & India Code<br/>4. Next step: Request DLSA counsel
    else Out of Scope or Low Confidence
        KB-->>App: No verified record matched
        App->>User: "We don't have verified information on this topic yet. To protect you, we do not guess."
        App->>Help: Refer to NALSA Toll-free Helpline 15100 / DLSA Office
    end
```

---

## 5. Dataset Architecture & Verification Protocol

To ensure legal accuracy and zero misinformation, every record in the dataset must strictly follow this protocol:

### Record Schema
```json
{
  "id": "UNIQUE_IDENTIFIER",
  "topic": "Category (e.g. Arrest Rights, Legal Aid, Women Protection)",
  "title": "Clear descriptive title",
  "summary": "Plain English summary (reading level: Grade 8)",
  "key_points": ["Point 1", "Point 2", "Point 3"],
  "next_steps": ["Action 1 (immediate)", "Action 2 (official body / helpline)"],
  "official_source_name": "Name of official statutory authority or act",
  "legal_basis": "Specific Act and Section / Constitutional Article",
  "official_source_url": "Direct https link to government/statutory portal",
  "jurisdiction": "India (National) or State-specific",
  "verification_date": "YYYY-MM-DD"
}
```

### Verification Checklist Before Adding Any Record
1. **Source Authenticity:** Is the information directly from official portals (`indiacode.nic.in`, `nalsa.gov.in`, `nhrc.nic.in`, `dopt.gov.in`)?
2. **Language Clarity:** Is legalese translated into short, simple sentences?
3. **Actionability:** Does it provide a concrete step (who to contact, what helpline number, where to go)?
4. **Attribution:** Does it cite the exact Act / Article and URL?
5. **Team Sign-off:** Has at least one team member verified the source and recorded the check date?

---

## 6. Model & AI Strategy (Options & Evaluation)

| Parameter | Proposal A: Cloud API (Gemini Flash) | Proposal B: Local Open-Source (Ollama / Llama 3.2) | Proposal C: Pure Retrieval (Current Prototype) |
| :--- | :--- | :--- | :--- |
| **Role of AI** | Converts retrieved verified text into conversational, natural answers | Offline local LLM synthesizes answers from verified prompt context | Structured deterministic formatter outputs verified card |
| **Hallucination Risk** | Near Zero (with strict system prompt: *"Only use provided context"*) | Low (with strict prompt) | **Absolute Zero** |
| **Internet Requirement** | Yes (Free API key) | No (Runs 100% offline) | No (Runs 100% offline) |
| **Hardware Requirement** | Any laptop / phone | Needs 8GB+ RAM, GPU preferred | Minimal (runs on any Python machine) |
| **Status** | **Proposed for next phase** | Proposed alternative | **Built & Working Now** |

---

## 7. Step-by-Step Development Roadmap

```mermaid
flowchart LR
    P1["Phase 1: Proof of Concept\n(STATUS: BUILT)\n• Python retrieval engine\n• 3 verified sample records\n• Fallback helpline mechanism"] --> P2["Phase 2: Dataset Expansion & Web UI\n(STATUS: NEXT STEP)\n• 10-15 verified topics\n• Streamlit / Web Chat UI\n• Topic quick-select chips"]
    P2 --> P3["Phase 3: AI Model Grounding\n(STATUS: PROPOSED)\n• Connect Gemini Flash API\n• Strict context-only prompting\n• Multi-language exploration"]
    P3 --> P4["Phase 4: Evaluation & Presentation\n(STATUS: PLANNED)\n• Presentation slide deck\n• Live demo testing\n• Faculty review prep"]
```

### Detailed Phase Breakdown:
* **Phase 1 (Completed):**
  - [x] Project scope, motto, and survey analysis defined.
  - [x] Directory structure set up at `C:\Users\SACHIN NAGARAJ\.gemini\antigravity\scratch\adhikar-saathi`.
  - [x] Initial verified dataset created: [starter_rights_dataset.json](file:///C:/Users/SACHIN%20NAGARAJ/.gemini/antigravity/scratch/adhikar-saathi/data/starter_rights_dataset.json).
  - [x] Core Python engine created and tested: [adhikar_core.py](file:///C:/Users/SACHIN%20NAGARAJ/.gemini/antigravity/scratch/adhikar-saathi/adhikar_core.py).
* **Phase 2 (Immediate Next Action):**
  - [ ] Add 7–10 critical citizen topics (Domestic Violence / 181, Consumer Rights, Child Protection / 1098, Cybercrime Reporting / 1930).
  - [ ] Build a lightweight interactive web UI (Streamlit or Flask) for live presentation demonstration.
* **Phase 3 (Model Selection & Integration):**
  - [ ] Integrate Gemini Flash API using `google-genai` / `google-generativeai` with strict grounding prompts.
* **Phase 4 (Final Presentation & Report):**
  - [ ] Prepare slide deck using RVITM ECE template.
  - [ ] Document project report and live demonstration recording.

---

## 8. Presentation Slide Deck Structure (Aligned with RVITM ECE Format)

1. **Title Slide:**
   * Project Title: *Know Your Rights: An AI-Powered Human Rights & Legal Support Guide*
   * App Name: *Adhikar Saathi*
   * Motto: *“Know your rights. Find your next step.”*
   * Team Members & USNs, Guide Name & Designation.
2. **Problem Statement & Motivation:**
   * Complexity of legal language, lack of awareness, fear of misinformation.
3. **Community Survey Insights:**
   * 48 Google Form responses chart (54.2% unsure who to trust, 50% language barrier, 87.5% demand for practical guide).
4. **Proposed Solution & Objectives:**
   * Simple language, verified sources only, next step guidance, safe fallback.
5. **System Architecture & Methodology:**
   * Architecture flowchart, RAG workflow, strict anti-hallucination guardrail.
6. **Dataset & Verification Process:**
   * Team-curated schema, official sources (India Code, NALSA, NHRC).
7. **Live Prototype Demonstration:**
   * Query match demo (Legal Aid, Arrest Rights), Safe fallback demo (unverified query).
8. **Conclusion & Future Scope:**
   * Local language support (Kannada/Hindi), audio accessibility, community legal literacy kiosks.
