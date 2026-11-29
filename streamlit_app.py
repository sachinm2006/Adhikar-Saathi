"""
Adhikar Saathi (ಅधिकार साथी) - Streamlit Web Application
Motto: "Know your rights. Find your next step."

Academic Context:
RV Institute of Technology and Management (RVITM), Bengaluru
Department of Electronics and Communication Engineering (ECE), Semester III
"""

import streamlit as st
import pandas as pd
from adhikar_core import (
    load_knowledge_base,
    generate_response,
    get_all_categories,
    EMERGENCY_HELPLINES,
    MYTHS_DATA,
    QUIZ_QUESTIONS,
    KARNATAKA_DLSA_LOCATIONS,
    FALLBACK_RESPONSE
)

st.set_page_config(
    page_title="Adhikar Saathi | Know Your Rights",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        margin-bottom: 2px;
    }
    .motto-banner {
        font-size: 1.15rem;
        font-weight: 500;
        color: #D97706;
        margin-bottom: 18px;
    }
    .badge-verified {
        background-color: #DEF7EC;
        color: #03543F;
        border: 1px solid #31C48D;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .badge-unverified {
        background-color: #FDE8E8;
        color: #9B1C1C;
        border: 1px solid #F98080;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .helpline-box {
        background-color: rgba(37, 99, 235, 0.12);
        border-left: 5px solid #2563EB;
        padding: 12px 16px;
        border-radius: 6px;
        margin: 10px 0px;
    }
    .source-box {
        background-color: rgba(156, 163, 175, 0.12);
        border: 1px solid rgba(156, 163, 175, 0.3);
        padding: 12px 16px;
        border-radius: 6px;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown('<div style="font-size: 2.8rem; margin-bottom: 4px;">🏛️</div>', unsafe_allow_html=True)
    st.markdown("## **Adhikar Saathi**")
    st.markdown("*“Know your rights. Find your next step.”*")
    st.divider()

    st.markdown("### 🎓 Academic Context")
    st.markdown("**Institution:** RVITM, Bengaluru")
    st.markdown("**Department:** ECE, Semester III")
    st.markdown("**Project:** Community Project Presentation")

    st.divider()
    st.info("⚠️ **Disclaimer:** Adhikar Saathi provides team-curated legal literacy from official Indian statutory sources (NALSA, NHRC, India Code) and does not replace formal legal counsel.")

# Header
col_h1, col_h2 = st.columns([4, 1])
with col_h1:
    st.markdown('<div class="main-header">⚖️ Adhikar Saathi (अधिकार साथी / ಅಧಿಕಾರ ಸಾಥಿ)</div>', unsafe_allow_html=True)
    st.markdown('<div class="motto-banner">“Know your rights. Find your next step.”</div>', unsafe_allow_html=True)

with col_h2:
    st.markdown('<span class="badge-verified">🛡️ Anti-Hallucination RAG</span>', unsafe_allow_html=True)
    st.caption("RVITM ECE Community Project")

# Tabs
tab_ask, tab_myths, tab_quiz, tab_dlsa, tab_browse, tab_survey = st.tabs([
    "💬 Ask AI Guide",
    "🎭 Myth Busters",
    "🏆 Rights IQ Quiz",
    "📍 Legal Aid & Helplines",
    "📚 Browse 10 Topics",
    "📊 Survey Insights"
])

# ================= TAB 1: ASK AI GUIDE =================
with tab_ask:
    st.markdown("##### Ask any question about your human rights, legal protections, or public services:")

    c_cat, c_lang = st.columns([2, 1])
    with c_cat:
        categories = get_all_categories()
        selected_category = st.selectbox("📂 Category Filter (Optional):", categories, index=0)
    with c_lang:
        selected_language = st.selectbox("🌐 Explanation Language:", ["English", "Kannada (ಕನ್ನಡ)", "Hindi (हिंदी)"])

    st.markdown("**💡 Quick Examples (Click to test):**")
    chip_cols = st.columns(4)
    quick_query = None
    if chip_cols[0].button("⚖️ Free Legal Aid"):
        quick_query = "Can I get a free lawyer if I cannot afford one?"
    if chip_cols[1].button("👮 Arrest & Police"):
        quick_query = "What are my rights if police stop or arrest me?"
    if chip_cols[2].button("💳 Cyber / Bank Fraud"):
        quick_query = "Someone stole money from my bank account via OTP scam"
    if chip_cols[3].button("👩 Women's Safety"):
        quick_query = "How to get protection from domestic violence and abuse?"

    user_query = st.text_input(
        "Enter your question in simple words:",
        value=quick_query if quick_query else "",
        placeholder="e.g., How can I inspect government files under RTI?"
    )

    if st.button("🔍 Find My Rights & Next Steps", type="primary", use_container_width=True) or user_query:
        if not user_query.strip():
            st.warning("Please type a question or click one of the quick example buttons above.")
        else:
            with st.spinner("Searching verified official knowledge base..."):
                response = generate_response(
                    query=user_query,
                    category_filter=selected_category,
                    language=selected_language
                )

            st.write("")
            if response["status"] == "verified":
                st.markdown(
                    f'<span class="badge-verified">✅ VERIFIED OFFICIAL RECORD</span> '
                    f'<strong>Confidence Score:</strong> {response["confidence_score"] * 100:.0f}% | '
                    f'<strong>Category:</strong> {response["category"]} | '
                    f'<strong>Topic:</strong> {response["matched_topic"]}',
                    unsafe_allow_html=True
                )
                st.subheader(response["title"])

                st.markdown("### 📖 Simple Explanation")
                st.info(response["simple_explanation"])

                c_points, c_steps = st.columns(2)
                with c_points:
                    st.markdown("### 📋 Key Rights You Have")
                    for pt in response["key_rights"]:
                        st.markdown(f"• {pt}")

                with c_steps:
                    st.markdown("### 🚀 Practical Next Steps")
                    for step in response["practical_next_steps"]:
                        st.markdown(f"✅ **{step}**")

                st.markdown(f"""
                <div class="helpline-box">
                    <strong>📞 Direct Helpline:</strong> {response['helpline']}
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"""
                <div class="source-box">
                    🏛️ <strong>Legal Basis:</strong> {response['legal_basis']}<br>
                    📑 <strong>Statutory Authority:</strong> {response['source']['name']}<br>
                    🔗 <strong>Official Portal:</strong> <a href="{response['source']['url']}" target="_blank">{response['source']['url']}</a><br>
                    🗓️ <em>Verified by Team on: {response['source']['verified_date']}</em>
                </div>
                """, unsafe_allow_html=True)

            else:
                st.markdown(
                    '<span class="badge-unverified">⚠️ OUT OF SCOPE / UNVERIFIED TOPIC</span>',
                    unsafe_allow_html=True
                )
                st.error("### 🛡️ Safe Anti-Hallucination Guardrail Activated")
                st.write(response["answer"])

                st.markdown("### 🤝 Recommended Human Legal Support:")
                for step in response["next_steps"]:
                    st.markdown(f"• **{step}**")

                st.markdown("### 🏛️ Official Statutory Helplines & Portals:")
                for src in response["official_sources"]:
                    st.markdown(f"- **{src['name']}:** [{src['url']}]({src['url']})")


# ================= TAB 2: MYTH BUSTERS 🎭 =================
with tab_myths:
    st.markdown("### 🎭 Legal Myth vs. Reality Flashcards")
    st.markdown("Common false beliefs vs. what Indian statutes actually provide:")

    for idx, m in enumerate(MYTHS_DATA):
        with st.expander(f"{m['icon']} Myth #{idx+1}: \"{m['myth']}\""):
            st.error(f"❌ **COMMON MYTH:** \"{m['myth']}\"")
            st.success(f"✅ **LEGAL REALITY:** {m['reality']}")
            st.markdown(f"**Statutory Basis:** `{m['statute']}`")
            st.markdown(f"**Official Source:** [{m['source']}]({m['source_url']})")


# ================= TAB 3: RIGHTS IQ QUIZ 🏆 =================
with tab_quiz:
    st.markdown("### 🏆 Citizen Rights IQ Quiz (Test Your Knowledge)")
    st.markdown("Answer these 5 essential citizen rights questions:")

    score = 0
    for q in QUIZ_QUESTIONS:
        st.markdown(f"**Q{q['id']}: {q['question']}**")
        ans = st.radio(f"Select your answer for Q{q['id']}:", q["options"], key=f"quiz_{q['id']}")
        if st.button(f"Submit Q{q['id']}", key=f"btn_quiz_{q['id']}"):
            if ans == q["options"][q["correct"]]:
                st.success(f"✅ Correct! {q['explanation']}")
            else:
                st.error(f"❌ Incorrect. {q['explanation']}")
            st.caption(f"Basis: {q['legal_basis']}")
        st.divider()


# ================= TAB 4: LEGAL AID & HELPLINES 📍 =================
with tab_dlsa:
    st.markdown("### 📍 Karnataka District Legal Services Authority (DLSA) Finder")
    st.markdown("Find your nearest District Court free legal aid clinic:")

    district_names = [d["district"] for d in KARNATAKA_DLSA_LOCATIONS]
    sel_dist = st.selectbox("Select District in Karnataka:", district_names)
    dist_info = next(d for d in KARNATAKA_DLSA_LOCATIONS if d["district"] == sel_dist)

    st.info(f"""
    **Office:** {dist_info['office']}  
    **Address:** {dist_info['address']}  
    **Helpline:** {dist_info['helpline']}  
    **Services:** {dist_info['services']}  
    """)

    st.markdown("### 📞 National Emergency Helplines")
    h_cols = st.columns(2)
    for idx, h in enumerate(EMERGENCY_HELPLINES):
        with h_cols[idx % 2]:
            st.markdown(f"""
            <div style="background-color: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 8px; padding: 12px; margin-bottom: 10px;">
                <div style="font-size: 1.2rem; font-weight: bold; color: #1E40AF;">📞 {h['number']}</div>
                <div style="font-weight: 600; color: #0F172A;">{h['name']}</div>
                <div style="font-size: 0.85rem; color: #475569;">{h['description']}</div>
            </div>
            """, unsafe_allow_html=True)


# ================= TAB 5: BROWSE 10 TOPICS =================
with tab_browse:
    st.markdown("### 📚 Official Verified Knowledge Base (10 Curated Topics)")
    kb_records = load_knowledge_base()
    for rec in kb_records:
        with st.expander(f"🔹 {rec['topic']} — {rec['title']} ({rec['category']})"):
            st.markdown(f"**Simple Summary:** {rec['summary']}")
            if rec.get("summary_kn"):
                st.markdown(f"**ಕನ್ನಡ ಸಾರಾಂಶ:** {rec['summary_kn']}")
            if rec.get("summary_hi"):
                st.markdown(f"**हिंदी सारांश:** {rec['summary_hi']}")

            st.markdown("**Key Rights:**")
            for kp in rec.get("key_points", []):
                st.markdown(f"- {kp}")

            st.markdown("**Actionable Steps:**")
            for ns in rec.get("next_steps", []):
                st.markdown(f"✅ {ns}")

            st.markdown(f"**Statutory Basis:** `{rec.get('legal_basis')}`")
            st.markdown(f"**Official Source:** [{rec.get('official_source_name')}]({rec.get('official_source_url')})")
            st.caption(f"Helpline: {rec.get('helpline')} | Verified: {rec.get('verification_date')}")


# ================= TAB 6: SURVEY INSIGHTS =================
with tab_survey:
    st.markdown("### 📊 Community Survey Findings (48 Google Form Responses)")
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        barrier_data = pd.DataFrame({
            "Barrier": [
                "Unsure which sources to trust",
                "Hard to understand legal terms",
                "Unfamiliar language",
                "Don't know where to get help"
            ],
            "Percentage (%)": [54.2, 50.0, 33.3, 25.0]
        })
        st.dataframe(barrier_data, hide_index=True, use_container_width=True)
        st.bar_chart(barrier_data.set_index("Barrier")["Percentage (%)"])

    with col_s2:
        format_data = pd.DataFrame({
            "Preferred Format": ["Short Text", "Video / Visual", "In-Person Help", "Audio"],
            "Percentage (%)": [50.0, 43.8, 29.2, 20.8]
        })
        st.dataframe(format_data, hide_index=True, use_container_width=True)
        st.metric(label="Citizens who voted YES for simple guide", value="87.5%", delta="42 out of 48 responses")
