import streamlit as st
import pandas as pd
import plotly.express as px

from analyzer import extract_pdf, analyze_resume


# PAGE CONFIGURATION
st.set_page_config(
    page_title="CareerSync | AI Resume Analyzer",
    page_icon="🚀",
    layout="wide"
)


# CUSTOM STYLING
st.markdown("""
<style>

.main {
    background-color: #f7f8fc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1 {
    color: #2563eb;
}

.stButton button {
    border-radius: 10px;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)


# HEADER
st.title("🚀 CareerSync")

st.subheader("AI-Powered Resume Analyzer & Job Matcher")

st.markdown("""
Welcome to **CareerSync**!

Analyze your resume against job descriptions,
discover skill gaps, and improve your career readiness.
""")

st.divider()


# INPUT SECTION
col1, col2 = st.columns(2)

with col1:

    st.subheader("📄 Upload Your Resume")

    uploaded_file = st.file_uploader(
        "Upload your resume in PDF format",
        type=["pdf"]
    )


with col2:

    st.subheader("💼 Job Description")

    job_description = st.text_area(
        "Paste the job description here",
        height=200,
        placeholder="Enter the job requirements and skills..."
    )


st.divider()


# ANALYSIS BUTTON
if st.button(
    "🔍 Analyze My Resume",
    type="primary",
    use_container_width=True
):

    if uploaded_file is None:

        st.error("Please upload your resume first.")

    elif not job_description.strip():

        st.error("Please enter a job description.")

    else:

        try:

            with st.spinner("CareerSync is analyzing your resume..."):

                resume_text = extract_pdf(uploaded_file)

                if not resume_text.strip():

                    st.error(
                        "No readable text found in the PDF. "
                        "Please upload a text-based PDF."
                    )

                    st.stop()

                results = analyze_resume(
                    resume_text,
                    job_description
                )


            st.success("Resume analysis completed successfully!")

            st.divider()


            # RESULTS DASHBOARD
            st.header("📊 Career Analysis Dashboard")

            metric1, metric2, metric3 = st.columns(3)

            metric1.metric(
                "Text Similarity",
                f"{results['similarity_score']}%"
            )

            metric2.metric(
                "Skill Coverage",
                f"{results['skill_coverage']}%"
            )

            metric3.metric(
                "Resume Skills",
                len(results['resume_skills'])
            )

            st.caption(
                "Text similarity and skill coverage are separate "
                "measurements, not hiring probabilities."
            )

            st.divider()


            # MATCHED AND MISSING SKILLS
            left, right = st.columns(2)

            with left:

                st.subheader("✅ Matched Skills")

                if results["matched_skills"]:

                    for skill in results["matched_skills"]:
                        st.success(skill)

                else:

                    st.info("No matching skills identified.")


            with right:

                st.subheader("⚠️ Missing Skills")

                if results["missing_skills"]:

                    for skill in results["missing_skills"]:
                        st.warning(skill)

                else:

                    st.success("No missing recognized skills!")


            st.divider()


            # SKILL VISUALIZATION
            st.header("📈 Skill Analysis")

            if results["required_skills"]:

                chart_data = pd.DataFrame({
                    "Category": ["Matched Skills", "Missing Skills"],
                    "Count": [
                        len(results["matched_skills"]),
                        len(results["missing_skills"])
                    ]
                })

                fig = px.pie(
                    chart_data,
                    names="Category",
                    values="Count",
                    title="Job Requirement Coverage",
                    hole=0.45
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    "No recognized technical skills found "
                    "in the job description."
                )


            st.divider()


            # CATEGORIZED SKILLS
            st.header("🧠 Your Technical Skills")

            if results["categorized_skills"]:

                for category, skills in (
                    results["categorized_skills"].items()
                ):

                    with st.expander(category):

                        st.write(", ".join(skills))

            else:

                st.info("No recognized skills found in your resume.")


            st.divider()


            # RECOMMENDATIONS
            st.header("🎯 Career Recommendations")

            if results["missing_skills"]:

                st.write(
                    "Consider learning or demonstrating "
                    "the following skills if they are relevant "
                    "to your target role:"
                )

                for skill in results["missing_skills"]:

                    st.markdown(f"- {skill}")

            else:

                st.success(
                    "Your resume contains all recognized "
                    "skills from this job description."
                )


            st.divider()


            # DOWNLOAD REPORT
            st.header("📥 Download Your Analysis Report")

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

            csv_data = report.to_csv(
                index=False
            ).encode("utf-8")

            st.download_button(
                label="Download Career Analysis Report",
                data=csv_data,
                file_name="CareerSync_Report.csv",
                mime="text/csv",
                use_container_width=True
            )


        except Exception as error:

            st.error(f"An error occurred: {error}")


# FOOTER
st.divider()

st.markdown("""
<div style="text-align:center; padding:15px;">

<h4>🚀 CareerSync</h4>

<p>Empowering Students. Connecting Skills. Building Careers.</p>

<p>Developed using Python, NLP, Scikit-learn and Streamlit.</p>

</div>
""", unsafe_allow_html=True)