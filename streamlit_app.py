"""
Adhikar Saathi (अधिकार साथी) - Streamlit Web Application
Republic of India • National Statutory Guidance & Legal Literacy Platform
Motto: "Know your rights. Find your next step."
"""

import streamlit as st
import pandas as pd
from adhikar_core import (
    load_knowledge_base,
    generate_response,
    get_all_categories,
    EMERGENCY_HELPLINES,
    MYTHS_DATA,
    QUIZ_ROUNDS,
    QUIZ_QUESTIONS,
    NATIONAL_LEGAL_AID_DIRECTORY,
    PAN_INDIA_STATES,
    KARNATAKA_DLSA_LOCATIONS,
    FALLBACK_RESPONSE
)

st.set_page_config(
    page_title="Adhikar Saathi | Citizen Legal Literacy & Statutory Guidance System",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        margin-bottom: 2px;
        letter-spacing: -0.02em;
    }
    .motto-banner {
        font-size: 1.1rem;
        font-weight: 500;
        color: #D97706;
        margin-bottom: 18px;
    }
    .badge-verified {
        background-color: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
        padding: 5px 12px;
        border-radius: 12px;
        font-size: 0.82rem;
        font-weight: 700;
    }
    .badge-unverified {
        background-color: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
        padding: 5px 12px;
        border-radius: 12px;
        font-size: 0.82rem;
        font-weight: 700;
    }
    .helpline-box {
        background-color: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-radius: 8px;
        padding: 12px 16px;
        margin: 12px 0;
        font-size: 0.95rem;
    }
    .source-box {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 12px 16px;
        margin-top: 10px;
        font-size: 0.85rem;
        color: #475569;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown('<div style="font-size: 2.5rem; margin-bottom: 4px;">🏛️</div>', unsafe_allow_html=True)
    st.markdown("## **Adhikar Saathi**")
    st.markdown("*National Citizen Legal Literacy System*")
    st.divider()

    st.markdown("### National Legal Access")
    st.markdown("**Jurisdiction:** Republic of India (All 28 States & 8 UTs)")
    st.markdown("**Statutory Basis:** Central Acts & Official Gazette")
    st.markdown("**Legal Aid Helplines:** NALSA 15100 • Tele-Law 14434")

    st.divider()
    st.info("Adhikar Saathi provides curated statutory literacy from authenticated Indian government repositories (NALSA, NHRC, India Code). It is designed for public awareness and does not replace formal legal counsel.")

# Header
col_h1, col_h2 = st.columns([4, 1])
with col_h1:
    st.markdown('<div class="main-header">Adhikar Saathi (अधिकार साथी • ಅಧಿಕಾರ ಸಾಥಿ)</div>', unsafe_allow_html=True)
    st.markdown('<div class="motto-banner">“Know your rights. Find your next step.”</div>', unsafe_allow_html=True)

with col_h2:
    st.markdown('<span class="badge-verified">Verified Statutory Repository</span>', unsafe_allow_html=True)
    st.caption("Republic of India • Gazette Records")

# Tabs
tab_ask, tab_myths, tab_quiz, tab_dlsa, tab_browse, tab_survey = st.tabs([
    "Citizen Rights Navigator",
    "Statutory Clarifications",
    "Literacy Assessment",
    "Legal Aid & DLSA",
    "Statutory Repository",
    "Survey Findings"
])

# ================= TAB 1: CITIZEN RIGHTS NAVIGATOR =================
with tab_ask:
    st.markdown("##### Consult verified legal protections, citizen entitlements, and procedural recourse:")

    c_cat, c_lang = st.columns([2, 1])
    with c_cat:
        categories = get_all_categories()
        selected_category = st.selectbox("Statutory Domain Filter (Optional):", categories, index=0)
    with c_lang:
        selected_language = st.selectbox("Advisory Language:", ["English", "Kannada (ಕನ್ನಡ)", "Hindi (हिंदी)"])

    st.markdown("**Frequently Consulted Inquiries:**")
    chip_cols = st.columns(4)
    quick_query = None
    if chip_cols[0].button("Free Legal Aid Counsel"):
        quick_query = "Can I get a free lawyer if I cannot afford one?"
    if chip_cols[1].button("Arrest & Detainment"):
        quick_query = "What are my rights if police stop or arrest me?"
    if chip_cols[2].button("Banking & UPI Fraud"):
        quick_query = "Someone stole money from my bank account via OTP scam"
    if chip_cols[3].button("Domestic Abuse Protections"):
        quick_query = "How to get protection from domestic violence and abuse?"

    user_query = st.text_input(
        "Enter your legal question in plain language:",
        value=quick_query if quick_query else "",
        placeholder="e.g. Can police arrest a citizen without an arrest warrant?"
    )

    if st.button("Search Statutory Repository", type="primary", use_container_width=True) or user_query:
        if not user_query.strip():
            st.warning("Please enter a legal question or select an inquiry topic above.")
        else:
            with st.spinner("Consulting verified statutory knowledge base..."):
                response = generate_response(
                    query=user_query,
                    category_filter=selected_category,
                    language=selected_language
                )

            st.write("")
            if response["status"] == "verified":
                st.markdown(
                    f'<span class="badge-verified">VERIFIED STATUTORY PROVISION</span> '
                    f'<strong>Statutory Match:</strong> {response["confidence_score"] * 100:.0f}% | '
                    f'<strong>Category:</strong> {response["category"]} | '
                    f'<strong>Matched Topic:</strong> {response["matched_topic"]}',
                    unsafe_allow_html=True
                )
                st.subheader(response["title"])

                st.markdown("### Plain Language Legal Summary")
                st.info(response["simple_explanation"])

                c_points, c_steps = st.columns(2)
                with c_points:
                    st.markdown("### Statutory Rights & Protections")
                    for pt in response["key_rights"]:
                        st.markdown(f"• {pt}")

                with c_steps:
                    st.markdown("### Prescribed Procedural Recourse")
                    for step in response["practical_next_steps"]:
                        st.markdown(f"✓ **{step}**")

                st.markdown(f"""
                <div class="helpline-box">
                    <strong>Statutory Helpline:</strong> {response['helpline']}
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"""
                <div class="source-box">
                    <strong>Statutory Authority:</strong> {response['legal_basis']}<br>
                    <strong>Governing Entity:</strong> {response['source']['name']}<br>
                    <strong>Official Gazette Portal:</strong> <a href="{response['source']['url']}" target="_blank">{response['source']['url']}</a><br>
                    <em>Verification Status: Authenticated against Government of India Gazette Repository ({response['source']['verified_date']})</em>
                </div>
                """, unsafe_allow_html=True)

            else:
                st.markdown(
                    '<span class="badge-unverified">NON-STATUTORY / OUT-OF-SCOPE MATTER</span>',
                    unsafe_allow_html=True
                )
                st.error("### Legal Misdirection Prevention Protocol Activated")
                st.write(response["answer"])

                st.markdown("### Recommended Institutional Recourse:")
                for step in response["next_steps"]:
                    st.markdown(f"• **{step}**")

                st.markdown("### Authorized Statutory Portals & Helplines:")
                for src in response["official_sources"]:
                    st.markdown(f"- **{src['name']}:** [{src['url']}]({src['url']})")


# ================= TAB 2: STATUTORY CLARIFICATIONS =================
with tab_myths:
    st.markdown("### Statutory Clarifications: Prevalent Misconceptions & The Law")
    st.markdown("Comparative evaluations reconciling widespread civic misunderstandings with authenticated Acts of Parliament:")

    for idx, m in enumerate(MYTHS_DATA):
        with st.expander(f"Misconception #{idx+1}: \"{m['myth']}\""):
            st.error(f"**COMMON MISCONCEPTION:** \"{m['myth']}\"")
            st.success(f"**STATUTORY REALITY:** {m['reality']}")
            st.markdown(f"**Statutory Authority:** `{m['statute']}`")
            st.markdown(f"**Governing Authority:** [{m['source']}]({m['source_url']})")


# ================= TAB 3: LITERACY ASSESSMENT (MULTI-ROUND) =================
with tab_quiz:
    st.markdown("### Citizen Legal Rights Literacy Assessment")
    st.markdown("Evaluate your practical understanding of fundamental constitutional protections, arrest procedures, court access, consumer remedies, and welfare laws across **4 structured rounds** (20 questions total):")

    round_options = [f"Round {r['id']}: {r['title']}" for r in QUIZ_ROUNDS] + ["All 4 Rounds (Full 20 Questions)"]
    selected_round_opt = st.selectbox("Select Assessment Round:", round_options)

    if selected_round_opt.startswith("Round"):
        r_id = int(selected_round_opt.split(":")[0].replace("Round", "").strip())
        displayed_questions = [q for q in QUIZ_QUESTIONS if q.get("round") == r_id]
        r_meta = next(r for r in QUIZ_ROUNDS if r["id"] == r_id)
        st.info(f"**{r_meta['badge']}: {r_meta['title']}** — {r_meta['description']}")
    else:
        displayed_questions = QUIZ_QUESTIONS

    score = 0
    answered_count = 0
    for q in displayed_questions:
        st.markdown(f"**Question {q['id']}:** {q['question']}")
        user_choice = st.radio(
            "Select the correct statutory answer:",
            q["options"],
            key=f"quiz_radio_{q['id']}",
            index=None
        )
        if user_choice is not None:
            answered_count += 1
            chosen_idx = q["options"].index(user_choice)
            if chosen_idx == q["correct"]:
                st.success(f"Correct: {q['explanation']}")
                score += 1
            else:
                st.error(f"Incorrect: {q['explanation']}")
            st.caption(f"Statutory Basis: {q['legal_basis']}")
        st.write("")

    if st.button("Calculate Assessment Score"):
        total_disp = len(displayed_questions)
        pct = (score / total_disp) * 100
        st.metric("Assessment Score", f"{score} / {total_disp}", f"{pct:.0f}%")
        if pct >= 90:
            st.success("🏆 Rank: Master Citizen Rights Champion — Comprehensive understanding of statutory safeguards.")
        elif pct >= 70:
            st.info("⚖️ Rank: Statutory Knowledge Advocate — Commendable grasp of fundamental citizen protections.")
        else:
            st.warning("📖 Rank: Citizen Rights Explorer — Keep referencing the statutory compendium to strengthen awareness.")


# ================= TAB 4: LEGAL AID & DLSA =================
with tab_dlsa:
    st.markdown("### National Legal Aid & DLSA Directory (All States & UTs)")
    st.markdown("Front Offices at High Courts, District Courts, and Taluka Courts across India providing free advocate representation and Lok Adalat dispute settlement:")

    col_d1, col_d2 = st.columns([1, 1])
    with col_d1:
        sel_state = st.selectbox("1. Select State / Union Territory:", PAN_INDIA_STATES, index=0)
        state_locations = [d for d in NATIONAL_LEGAL_AID_DIRECTORY if d["state"] == sel_state]
        dist_names = [d["district"] for d in state_locations]
        sel_dist = st.selectbox("2. Select District Court / Legal Clinic:", dist_names)
        sel_loc = next(d for d in state_locations if d["district"] == sel_dist)

        st.markdown(f"#### {sel_loc['office']}")
        st.markdown(f"**State:** `{sel_loc['state']}`")
        st.markdown(f"**Court Complex Address:** {sel_loc['address']}")
        st.markdown(f"**Statutory Services:** {sel_loc['services']}")
        st.markdown(f"**Direct Helpline:** `{sel_loc['helpline']}`")
        st.markdown(f"[Navigate via Google Maps](https://www.google.com/maps/search/?api=1&query={sel_loc['maps_query'].replace(' ', '+')})")
        if sel_loc.get("slsa_portal"):
            st.markdown(f"[Official State SLSA Portal]({sel_loc['slsa_portal']})")

    with col_d2:
        st.markdown("#### National Statutory Helplines")
        df_helplines = pd.DataFrame(EMERGENCY_HELPLINES)[["category", "name", "number", "description"]]
        df_helplines.columns = ["Domain", "Authority / Service", "Helpline Number", "Statutory Scope"]
        st.dataframe(df_helplines, hide_index=True, use_container_width=True)


# ================= TAB 5: STATUTORY REPOSITORY =================
with tab_browse:
    st.markdown("### Curated Statutory Act Compendium")
    st.markdown("10 authenticated provisions indexed from India Code and relevant Gazette notifications:")

    topics_all = load_knowledge_base()
    for t in topics_all:
        with st.expander(f"[{t['id']}] {t['topic']} - {t['title']}"):
            st.markdown(f"**Summary (English):** {t['summary']}")
            if t.get("summary_kn"):
                st.markdown(f"**ಕನ್ನಡ ವಿವರಣೆ:** {t['summary_kn']}")
            if t.get("summary_hi"):
                st.markdown(f"**हिंदी विवरण:** {t['summary_hi']}")

            col_r1, col_r2 = st.columns(2)
            with col_r1:
                st.markdown("**Statutory Rights:**")
                for kp in t["key_points"]:
                    st.markdown(f"- {kp}")
            with col_r2:
                st.markdown("**Procedural Recourse:**")
                for ns in t["next_steps"]:
                    st.markdown(f"- {ns}")

            st.caption(f"Statutory Basis: {t['legal_basis']} | Authority: {t['official_source_name']} ({t['official_source_url']})")


# ================= TAB 6: SURVEY FINDINGS =================
with tab_survey:
    st.markdown("### Empirical Civic Survey Findings")
    st.markdown("Field research insights driving the architectural requirements and simplification strategy of Adhikar Saathi:")

    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    col_m1.metric("Trust Deficit", "54.2%", "Unsure which sources to trust")
    col_m2.metric("Language Complexity", "50.0%", "Legal jargon inaccessible")
    col_m3.metric("Linguistic Barrier", "33.3%", "Unfamiliar language constraints")
    col_m4.metric("Community Demand", "87.5%", "Voted for simple guidance")

    col_s1, col_s2 = st.columns(2)
    with col_s1:
        barrier_data = pd.DataFrame({
            "Reported Civic Barrier": [
                "Unsure which sources to trust",
                "Hard to understand legal terms",
                "Unfamiliar language constraints",
                "Unaware where to seek aid"
            ],
            "Percentage (%)": [54.2, 50.0, 33.3, 25.0]
        })
        st.dataframe(barrier_data, hide_index=True, use_container_width=True)
        st.bar_chart(barrier_data.set_index("Reported Civic Barrier")["Percentage (%)"])

    with col_s2:
        format_data = pd.DataFrame({
            "Preferred Format": [
                "Plain Text Summaries",
                "Visual / Flowchart Guidance",
                "In-Person DLSA Consultation",
                "Audio / Vernacular Voice Support"
            ],
            "Percentage (%)": [50.0, 43.8, 29.2, 20.8]
        })
        st.dataframe(format_data, hide_index=True, use_container_width=True)
        st.metric(label="Citizens who voted YES for simple guide", value="87.5%")
