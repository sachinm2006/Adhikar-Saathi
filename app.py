"""
Adhikar Saathi (अधिकार साथी) - Streamlit Web Application
Motto: "Know your rights. Find your next step."

Academic Context:
RV Institute of Technology and Management (RVITM), Bengaluru
Department of Electronics and Communication Engineering (ECE), Semester III
Team: Sachin Nagaraj Mevundi, Mohammed Suhail, Shreedhar Jambagi, Samyam Vinay B
Guide: Dr. Divyashree M, Assistant Professor, Dept. of ECE
"""

import streamlit as st
import pandas as pd
from adhikar_core import (
    load_knowledge_base,
    generate_response,
    get_all_categories,
    EMERGENCY_HELPLINES,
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
        color: #1E3A8A;
        margin-bottom: 0px;
    }
    .motto-banner {
        font-size: 1.15rem;
        font-weight: 500;
        color: #B45309;
        margin-bottom: 18px;
    }
    .badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-right: 6px;
    }
    .badge-verified {
        background-color: #DEF7EC;
        color: #03543F;
        border: 1px solid #31C48D;
    }
    .badge-unverified {
        background-color: #FDE8E8;
        color: #9B1C1C;
        border: 1px solid #F98080;
    }
    .helpline-box {
        background-color: #EFF6FF;
        border-left: 5px solid #2563EB;
        padding: 12px 16px;
        border-radius: 6px;
        margin: 10px 0px;
    }
    .source-box {
        background-color: #F9FAFB;
        border: 1px solid #E5E7EB;
        padding: 12px 16px;
        border-radius: 6px;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/5/55/Emblem_of_India.svg/200px-Emblem_of_India.svg.png", width=70)
    st.markdown("## **Adhikar Saathi**")
    st.markdown("*“Know your rights. Find your next step.”*")
    st.divider()

    st.markdown("### 🎓 Academic Context")
    st.markdown("**Institution:** RVITM, Bengaluru")
    st.markdown("**Department:** ECE, Semester III")
    st.markdown("**Project:** Community Project Presentation")
    st.markdown("**Guide:** Dr. Divyashree M (Assistant Professor)")

    st.divider()
    st.markdown("### 👥 Student Team")
    st.markdown("""
    - **Sachin Nagaraj Mevundi** (1RF25EC054)
    - **Mohammed Suhail** (1RF25EC037)
    - **Shreedhar Jambagi** (1RF25EC059)
    - **Samyam Vinay B** (1RF25EC056)
    """)

    st.divider()
    st.info("⚠️ **Disclaimer:** Adhikar Saathi provides team-curated legal literacy from official Indian statutory sources (NALSA, NHRC, India Code) and does not replace formal legal counsel.")

# Header
col_h1, col_h2 = st.columns([4, 1])
with col_h1:
    st.markdown('<div class="main-header">⚖️ Adhikar Saathi (ಅधिकार साथी)</div>', unsafe_allow_html=True)
    st.markdown('<div class="motto-banner">“Know your rights. Find your next step.”</div>', unsafe_allow_html=True)

with col_h2:
    st.markdown('<span class="badge badge-verified">🛡️ Anti-Hallucination RAG</span>', unsafe_allow_html=True)
    st.caption("RVITM ECE Community Project")

# Tabs
tab_ask, tab_browse, tab_helplines, tab_survey = st.tabs([
    "💬 Ask AI Guide",
    "📚 Browse Rights (10 Topics)",
    "📞 Emergency Helplines",
    "📊 Survey & Motivation"
])

# ================= TAB 1: ASK AI GUIDE =================
with tab_ask:
    st.markdown("##### Ask any question about your human rights, legal protections, or public services:")

    # Filter Controls
    c_cat, c_lang = st.columns([2, 1])
    with c_cat:
        categories = get_all_categories()
        selected_category = st.selectbox("📂 Category Filter (Optional):", categories, index=0)
    with c_lang:
        selected_language = st.selectbox("🌐 Explanation Language:", ["English", "Kannada (ಕನ್ನಡ)", "Hindi (हिंदी)"])

    # Quick prompt chips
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
                # Header card
                st.markdown(
                    f'<span class="badge badge-verified">✅ VERIFIED OFFICIAL RECORD</span> '
                    f'<strong>Confidence Score:</strong> {response["confidence_score"] * 100:.0f}% | '
                    f'<strong>Category:</strong> {response["category"]} | '
                    f'<strong>Topic:</strong> {response["matched_topic"]}',
                    unsafe_allow_html=True
                )
                st.subheader(response["title"])

                # Simple summary
                st.markdown("### 📖 Simple Explanation")
                st.info(response["simple_explanation"])

                # Key Points & Next Steps
                c_points, c_steps = st.columns(2)
                with c_points:
                    st.markdown("### 📋 Key Rights You Have")
                    for pt in response["key_rights"]:
                        st.markdown(f"• {pt}")

                with c_steps:
                    st.markdown("### 🚀 Practical Next Steps")
                    for step in response["practical_next_steps"]:
                        st.markdown(f"✅ **{step}**")

                # Helplines & Source
                st.markdown(f"""
                <div class="helpline-box">
                    <strong>📞 Direct Helpline:</strong> {response['helpline']}
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"""
                <div class="source-box">
                    🏛️ <strong>Official Legal Basis:</strong> {response['legal_basis']}<br>
                    📑 <strong>Statutory Authority:</strong> {response['source']['name']}<br>
                    🔗 <strong>Official Government Portal:</strong> <a href="{response['source']['url']}" target="_blank">{response['source']['url']}</a><br>
                    🗓️ <em>Verified by Team on: {response['source']['verified_date']}</em>
                </div>
                """, unsafe_allow_html=True)

            else:
                # SAFE FALLBACK TRIGGERED
                st.markdown(
                    '<span class="badge badge-unverified">⚠️ OUT OF SCOPE / UNVERIFIED TOPIC</span>',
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


# ================= TAB 2: BROWSE KNOWLEDGE BASE =================
with tab_browse:
    st.markdown("### 📚 Official Verified Knowledge Base (10 Curated Topics)")
    st.caption("All topics are verified by the team using India Code, NALSA, and NHRC statutory materials.")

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


# ================= TAB 3: EMERGENCY HELPLINES =================
with tab_helplines:
    st.markdown("### 📞 National Human Rights & Emergency Helpline Directory")
    st.markdown("If you need immediate assistance or face an urgent crisis, reach out directly to these official toll-free services:")

    h_cols = st.columns(2)
    for idx, h in enumerate(EMERGENCY_HELPLINES):
        with h_cols[idx % 2]:
            st.markdown(f"""
            <div style="background-color: #F8FAFC; border: 1px solid #CBD5E1; border-radius: 8px; padding: 14px; margin-bottom: 12px;">
                <div style="font-size: 1.25rem; font-weight: bold; color: #1E40AF;">📞 {h['number']}</div>
                <div style="font-weight: 600; color: #0F172A; margin: 4px 0;">{h['name']}</div>
                <div style="font-size: 0.9rem; color: #475569;">{h['description']}</div>
                <span style="font-size: 0.75rem; background: #E2E8F0; padding: 2px 6px; border-radius: 4px; margin-top: 6px; display: inline-block;">Category: {h['category']}</span>
            </div>
            """, unsafe_allow_html=True)


# ================= TAB 4: COMMUNITY SURVEY & MOTIVATION =================
with tab_survey:
    st.markdown("### 📊 Community Survey Findings (48 Google Form Responses)")
    st.markdown("This project is directly motivated by empirical community data gathered by our team at RVITM:")

    col_s1, col_s2 = st.columns(2)

    with col_s1:
        st.markdown("#### 1. Main Barriers Faced by Citizens")
        barrier_data = pd.DataFrame({
            "Barrier": [
                "Unsure which sources to trust",
                "Hard to understand legal terms",
                "Unfamiliar language",
                "Don't know where to get help"
            ],
            "Percentage (%)": [54.2, 50.0, 33.3, 25.0],
            "Count (out of 48)": [26, 24, 16, 12]
        })
        st.dataframe(barrier_data, hide_index=True, use_container_width=True)
        st.bar_chart(barrier_data.set_index("Barrier")["Percentage (%)"])

    with col_s2:
        st.markdown("#### 2. Preferred Formats for Rights Information")
        format_data = pd.DataFrame({
            "Preferred Format": ["Short Text", "Video / Visual", "In-Person Help", "Audio"],
            "Percentage (%)": [50.0, 43.8, 29.2, 20.8],
            "Count (out of 48)": [24, 21, 14, 10]
        })
        st.dataframe(format_data, hide_index=True, use_container_width=True)

        st.markdown("#### 3. Would a simple guide with trusted contacts be useful?")
        st.metric(label="Citizens who said YES", value="87.5%", delta="42 out of 48 responses")
        st.caption("10.4% were unsure (5), 2.1% said no (1).")

    st.divider()
    st.markdown("#### 💡 How Adhikar Saathi Directly Addresses These Survey Findings:")
    st.markdown("""
    1. **54.2% Unsure what to trust** $\\rightarrow$ **Strict Anti-Hallucination RAG:** All answers cite exact Acts and official portals (NALSA, NHRC, India Code).
    2. **50.0% Hard to understand** $\\rightarrow$ **Plain-English Translation:** Legalese is simplified into bullet-point rights and immediate next steps.
    3. **33.3% Unfamiliar language** $\\rightarrow$ **Multilingual Support:** English, Kannada, and Hindi summary previews.
    4. **87.5% Demand for practical steps** $\\rightarrow$ **Actionable Contact Directory:** Every card provides exact helpline numbers (15100, 181, 1930) and DLSA office instructions.
    """)
