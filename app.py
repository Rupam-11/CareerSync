
import streamlit as st
import pandas as pd
import plotly.express as px

from analyzer import extract_pdf, analyze_resume


st.set_page_config(
    page_title="CareerSync | AI Resume Analyzer",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)



# CUSTOM STYLING
st.markdown("""
<style>

.main {
    background-color: #f5f7fb;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1 {
    color: #1e3a8a;
    font-weight: 800;
}

h2, h3 {
    color: #1e40af;
}


[data-testid="stMetric"] {
    background-color: #1e293b;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #334155;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2);
}

[data-testid="stMetricLabel"] {
    color: #cbd5e1 !important;
}

[data-testid="stMetricLabel"] p {
    color: #cbd5e1 !important;
}

[data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-weight: 700;
}

[data-testid="stMetricDelta"] {
    color: #93c5fd !important;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

[data-testid="stSidebar"] * {
    color: white;
}

.stButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 8px;
    border: none;
    font-weight: 600;
}

.stButton button:hover {
    background-color: #1d4ed8;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# HEADER
st.title("🚀 CareerSync")

st.subheader("AI-Powered Resume Analyzer & Job Matcher")

st.write(
    "Analyze resumes, discover skill gaps "
    "and compare candidates intelligently."
)

st.divider()


# NAVIGATION

with st.sidebar:

    st.title("🚀 CareerSync")

    st.caption("AI-Powered Career Assistant")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Resume Analysis",
            "Candidate Comparison",
            "About CareerSync"
        ]
    )



# ==================================================
# FEATURE 1: SINGLE RESUME ANALYSIS
# ==================================================

if page == "Resume Analysis":

    st.header("📄 Individual Resume Analysis")

    col1, col2 = st.columns(2)

    with col1:

        uploaded_file = st.file_uploader(
            "Upload your resume",
            type=["pdf"],
            key="single_resume"
        )

    with col2:

        job_description = st.text_area(
            "Paste job description",
            height=180,
            key="single_job"
        )

    if st.button(
        "Analyze My Resume",
        type="primary",
        use_container_width=True
    ):

        if uploaded_file is None:

            st.error("Please upload a resume.")

        elif not job_description.strip():

            st.error("Please enter a job description.")

        else:

            try:

                with st.spinner("Analyzing resume..."):

                    resume_text = extract_pdf(uploaded_file)

                    if not resume_text.strip():
                        st.error("No readable text found in PDF.")
                        st.stop()

                    results = analyze_resume(
                        resume_text,
                        job_description
                    )

                st.success("Analysis completed!")

                st.subheader("📊 Analysis Dashboard")

                
                c1, c2, c3, c4 = st.columns(4)

                c1.metric(
                    "Text Similarity",
                    f"{results['similarity_score']}%"
                )

                c2.metric(
                    "Skill Coverage",
                    f"{results['skill_coverage']}%"
                )

                c3.metric(
                    "Resume Improvement Score",
                    f"{results['improvement_score']}%"
                )

                c4.metric(
                    "Resume Skills",
                    len(results["resume_skills"])
                )


                st.caption(
                    "These scores are matching measurements, "
                    "not hiring probabilities."
                )
                score = results["improvement_score"]

                st.subheader("📌 Resume Strength")

                if score >= 80:
                    st.success("Excellent Match! Your resume aligns well with this job.")

                elif score >= 60:
                    st.info("Good Match! A few improvements can strengthen your resume.")

                elif score >= 40:
                    st.warning("Average Match. Focus on developing the missing skills.")

                else:
                    st.error("Needs Improvement. Consider strengthening your relevant skills.")

                left, right = st.columns(2)

                with left:

                    st.subheader("✅ Matched Skills")

                    for skill in results["matched_skills"]:
                        st.success(skill)

                    if not results["matched_skills"]:
                        st.info("No matched skills.")

                with right:

                    st.subheader("⚠️ Missing Skills")

                    for skill in results["missing_skills"]:
                        st.warning(skill)

                    if not results["missing_skills"]:
                        st.success("No missing recognized skills.")

                if results["required_skills"]:

                    chart_data = pd.DataFrame({
                        "Category": ["Matched", "Missing"],
                        "Count": [
                            len(results["matched_skills"]),
                            len(results["missing_skills"])
                        ]
                    })

                    fig = px.pie(
                        chart_data,
                        names="Category",
                        values="Count",
                        hole=0.45,
                        title="Skill Coverage"
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True
                    )

                st.subheader("🧠 Technical Skills")

                for category, skills in (
                    results["categorized_skills"].items()
                ):

                    with st.expander(category):
                        st.write(", ".join(skills))

                st.divider()

                st.subheader("🎯 Personalized Skill Improvement Roadmap")

                recommendations = results["recommendations"]

                if recommendations:

                    st.write(
                        "Based on your missing skills, "
                        "here are some recommended learning resources."
                    )

                    for category, items in recommendations.items():

                        with st.expander(category, expanded=True):

                            for item in items:

                                st.markdown(
                                    f"**{item['skill'].title()}**"
                                )

                                st.write(
                                    "📚 Recommended Resource: "
                                    + item["resource"]
                                )

                                st.divider()

                else:

                    st.success(
                        "Excellent! Your resume covers all "
                        "recognized skills required by this job."
                    )
                
                st.divider()

                st.subheader("💡 Actionable Resume Improvement Tips")

                suggestions = []

                if results["missing_skills"]:
                    suggestions.append(
                        "Learn and demonstrate these missing skills: "
                        + ", ".join(results["missing_skills"])
                    )

                if results["similarity_score"] < 50:
                    suggestions.append(
                        "Customize your resume summary and project descriptions "
                        "to better reflect the job description."
                    )

                if results["skill_coverage"] < 70:
                    suggestions.append(
                        "Add relevant academic projects that demonstrate "
                        "the technical skills required for this role."
                    )

                if len(results["resume_skills"]) < 5:
                    suggestions.append(
                        "Include more relevant technical skills that you can "
                        "genuinely demonstrate."
                    )

                suggestions.append(
                    "Use measurable results in your project descriptions "
                    "where possible."
                )

                for index, suggestion in enumerate(suggestions, start=1):
                    st.write(f"**{index}.** {suggestion}")

                st.divider()

                st.subheader("📊 Visual Skill Gap Analysis")

                skill_chart_data = pd.DataFrame({
                    "Skill Type": ["Matched Skills", "Missing Skills"],
                    "Number of Skills": [
                        len(results["matched_skills"]),
                        len(results["missing_skills"])
                    ]
                })

                skill_chart = px.bar(
                    skill_chart_data,
                    x="Number of Skills",
                    y="Skill Type",
                    orientation="h",
                    text="Number of Skills",
                    title="Resume Skill Gap Overview"
                )

                st.plotly_chart(
                    skill_chart,
                    use_container_width=True
                )


                report = pd.DataFrame({
                    "Metric": [
                        "Text Similarity",
                        "Skill Coverage",
                        "Matched Skills",
                        "Missing Skills"
                    ],
                    "Result": [
                        f"{results['similarity_score']}%",
                        f"{results['skill_coverage']}%",
                        ", ".join(results["matched_skills"]),
                        ", ".join(results["missing_skills"])
                    ]
                })

                st.download_button(
                    "📥 Download Analysis Report",
                    report.to_csv(index=False).encode("utf-8"),
                    file_name="CareerSync_Report.csv",
                    mime="text/csv"
                )

            except Exception as error:

                st.error(f"Analysis error: {error}")


# ==================================================
# FEATURE 2: MULTIPLE RESUME COMPARISON
# ==================================================

elif page == "Candidate Comparison":

    st.header("👥 Multiple Candidate Comparison")

    st.write(
        "Upload multiple resumes and compare candidates "
        "against the same job description."
    )

    uploaded_files = st.file_uploader(
        "Upload multiple candidate resumes (PDF)",
        type=["pdf"],
        accept_multiple_files=True,
        key="multiple_resumes"
    )

    job_description = st.text_area(
        "Enter the job description",
        height=180,
        key="comparison_job"
    )

    if st.button(
        "Compare Candidates",
        type="primary",
        use_container_width=True
    ):

        if not uploaded_files:

            st.error("Please upload at least one resume.")

        elif not job_description.strip():

            st.error("Please enter a job description.")

        else:

            comparison_results = []
            failed_files = []

            progress = st.progress(0)

            with st.spinner("Comparing candidate resumes..."):

                for index, uploaded_file in enumerate(uploaded_files):

                    try:

                        resume_text = extract_pdf(uploaded_file)

                        if not resume_text.strip():

                            failed_files.append(
                                f"{uploaded_file.name}: No readable text"
                            )

                            progress.progress(
                                (index + 1) / len(uploaded_files)
                            )

                            continue

                        result = analyze_resume(
                            resume_text,
                            job_description
                        )

                        comparison_results.append({

                            "Candidate": uploaded_file.name,

                            "Text Similarity": (
                                result["similarity_score"]
                            ),

                            "Skill Coverage": (
                                result["skill_coverage"]
                            ),

                            "Matched Skills": len(
                                result["matched_skills"]
                            ),

                            "Missing Skills": len(
                                result["missing_skills"]
                            ),

                            "Matched Skill Names": ", ".join(
                                result["matched_skills"]
                            ),

                            "Missing Skill Names": ", ".join(
                                result["missing_skills"]
                            )

                        })

                    except Exception as error:

                        failed_files.append(
                            f"{uploaded_file.name}: {error}"
                        )

                    progress.progress(
                        (index + 1) / len(uploaded_files)
                    )

            if comparison_results:

                df = pd.DataFrame(comparison_results)

                df = df.sort_values(
                    by=[
                        "Skill Coverage",
                        "Text Similarity"
                    ],
                    ascending=False
                ).reset_index(drop=True)

                df.insert(
                    0,
                    "Rank",
                    range(1, len(df) + 1)
                )

                st.success(
                    f"Successfully analyzed "
                    f"{len(df)} candidate(s)!"
                )

                if failed_files:

                    st.warning(
                        f"{len(failed_files)} file(s) "
                        "could not be analyzed."
                    )

                    with st.expander("View failed files"):

                        for item in failed_files:
                            st.write(item)

                st.divider()

                st.subheader("🏆 Candidate Rankings")

                st.dataframe(
                    df[[
                        "Rank",
                        "Candidate",
                        "Text Similarity",
                        "Skill Coverage",
                        "Matched Skills",
                        "Missing Skills"
                    ]],
                    use_container_width=True,
                    hide_index=True
                )

                st.divider()

                st.subheader("📊 Candidate Comparison")

                chart = px.bar(
                    df,
                    x="Candidate",
                    y="Skill Coverage",
                    color="Candidate",
                    title="Candidate Skill Coverage",
                    text="Skill Coverage"
                )

                st.plotly_chart(
                    chart,
                    use_container_width=True
                )

                chart2 = px.bar(
                    df,
                    x="Candidate",
                    y="Text Similarity",
                    color="Candidate",
                    title="Candidate Text Similarity",
                    text="Text Similarity"
                )

                st.plotly_chart(
                    chart2,
                    use_container_width=True
                )

                st.divider()

                st.subheader("🔍 Individual Candidate Details")

                for _, row in df.iterrows():

                    with st.expander(
                        f"Rank {row['Rank']} - {row['Candidate']}"
                    ):

                        st.write(
                            "**Matched Skills:**",
                            row["Matched Skill Names"] or "None"
                        )

                        st.write(
                            "**Missing Skills:**",
                            row["Missing Skill Names"] or "None"
                        )

                        st.write(
                            "**Skill Coverage:**",
                            f"{row['Skill Coverage']}%"
                        )

                        st.write(
                            "**Text Similarity:**",
                            f"{row['Text Similarity']}%"
                        )

                st.divider()

                csv_report = df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "📥 Download Candidate Comparison Report",
                    data=csv_report,
                    file_name="CareerSync_Candidate_Comparison.csv",
                    mime="text/csv",
                    use_container_width=True
                )

                st.caption(
                    "Rankings prioritize skill coverage, "
                    "with text similarity used as a tie-breaker. "
                    "They are decision-support metrics, not "
                    "automated hiring recommendations."
                )

            else:

                st.error(
                    "No resumes could be analyzed. "
                    "Please check your PDF files."
                )


# ==================================================
# FEATURE 3: DASHBOARD HOME
# ==================================================

elif page == "Dashboard":

    st.title("🚀 Welcome to CareerSync")

    st.subheader(
        "Your AI-Powered Career Assistant"
    )

    st.write(
        "Analyze resumes, discover skill gaps, "
        "compare candidates and improve job readiness."
    )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📄 Resume Analysis")
        st.write(
            "Upload a resume and evaluate its "
            "compatibility with a job description."
        )

    with col2:
        st.subheader("👥 Candidate Comparison")
        st.write(
            "Compare multiple resumes and identify "
            "their matching skills."
        )

    st.divider()

    st.subheader("✨ CareerSync Features")

    st.markdown("""
    - Resume text extraction from PDF files
    - AI-based text similarity using TF-IDF
    - Technical skill identification
    - Skill coverage calculation
    - Resume improvement scoring
    - Personalized learning recommendations
    - Candidate ranking and comparison
    - Downloadable CSV reports
    """)

    st.info(
        "Select Resume Analysis or Candidate Comparison "
        "from the sidebar to get started."
    )


# ==================================================
# FEATURE 4: ABOUT CAREERSYNC
# ==================================================

elif page == "About CareerSync":

    st.title("ℹ️ About CareerSync")

    st.subheader(
        "Empowering Students. Connecting Skills. Building Careers."
    )

    st.write(
        "CareerSync is a resume analysis and job matching "
        "application developed using Python and Streamlit."
    )

    st.divider()

    st.subheader("🛠️ Technology Stack")

    st.markdown("""
    - Python
    - Streamlit
    - Scikit-learn
    - Natural Language Processing techniques
    - Pandas
    - Plotly
    - PyPDF2
    """)

    st.subheader("🎯 Project Objective")

    st.write(
        "To help candidates understand how their resumes "
        "match job descriptions and identify areas for improvement."
    )

# FOOTER
st.divider()

st.markdown(
    """
    <div style="text-align:center; padding:15px;">
        <h4>🚀 CareerSync</h4>
        <p>Empowering Students. Connecting Skills. Building Careers.</p>
        <p>Developed using Python, NLP, Scikit-learn and Streamlit.</p>
    </div>
    """,
    unsafe_allow_html=True
)


