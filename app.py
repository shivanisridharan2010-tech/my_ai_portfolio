import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from groq import Groq


# Load the API key from the .env file
load_dotenv()
api_key = os.getenv("GROQ_API_KEY")

# Page configuration
st.set_page_config(
    page_title="Student Performance Insight Assistant",
    page_icon="📚",
    layout="wide",
)

# Application title
st.title("📚 Student Performance Insight Assistant")
st.write(
    "Analyze student marks, understand subject performance, "
    "and identify students who may need additional academic support."
)
st.divider()

# CSV upload
st.header("📂 Upload Student Marks")
uploaded_file = st.file_uploader(
    "Upload your student marks CSV file",
    type=["csv"],
)

if uploaded_file is None:
    st.info("Please upload a CSV file to get started.")
else:
    try:
        df = pd.read_csv(uploaded_file)

        if df.empty:
            st.warning("The uploaded CSV file is empty.")
        else:
            st.success("CSV uploaded successfully!")

            st.subheader("👨‍🎓 Student Marks")
            st.dataframe(df, use_container_width=True)

            # Exclude the Student column from numeric mark columns.
            columns_to_exclude = ["Student"] if "Student" in df.columns else []
            numeric_df = (
                df.drop(columns=columns_to_exclude)
                .select_dtypes(include="number")
            )

            if numeric_df.empty:
                st.warning(
                    "No numeric subject-mark columns were found. "
                    "Check that subject marks are stored as numbers in the CSV."
                )
            else:
                # Performance statistics
                st.divider()
                st.header("📊 Performance Statistics")

                statistics = numeric_df.describe().round(2)
                st.dataframe(statistics, use_container_width=True)

                averages = numeric_df.mean().round(2)

                st.subheader("📈 Average Marks by Subject")
                st.bar_chart(averages)

                st.subheader("Subject-wise Average")
                for subject, average in averages.items():
                    st.write(f"**{subject}:** {average:.2f}")

                # Overall AI insights
                st.divider()
                st.header("🤖 AI Student Performance Insights")

                if st.button("✨ Generate AI Insights", type="primary"):
                    if not api_key:
                        st.error(
                            "Groq API key not found. Add "
                            "GROQ_API_KEY=your_key to your .env file."
                        )
                    else:
                        try:
                            client = Groq(api_key=api_key)

                            summary = statistics.to_string()
                            subject_averages = averages.to_string()

                            prompt = f"""
You are an expert student performance analyst.

Analyze the following supplied student performance statistics.

Performance statistics:
{summary}

Subject-wise averages:
{subject_averages}

Provide a report with these sections:
1. Overall Student Performance
2. Subject-wise Performance Analysis
3. Strongest Performing Subject
4. Subject Requiring Most Improvement
5. Recommendations for Students
6. Recommendations for Teachers
7. Conclusion

Use simple language. Base your analysis only on the supplied statistics.
Do not invent information or assume a passing mark.
"""

                            with st.spinner("Generating AI insights..."):
                                response = client.chat.completions.create(
                                    model="openai/gpt-oss-20b",
                                    messages=[
                                        {
                                            "role": "system",
                                            "content": (
                                                "You are a professional student "
                                                "performance analysis assistant."
                                            ),
                                        },
                                        {"role": "user", "content": prompt},
                                    ],
                                    max_completion_tokens=1500,
                                )

                            st.success("AI insights generated successfully!")
                            st.markdown(response.choices[0].message.content)

                        except Exception as e:
                            st.error(f"Groq API error: {e}")

                # Student failure-risk indicators
                st.divider()
                st.header("🔮 Student Failure Risk Predictor")
                st.write(
                    "Use previous marks to flag students who may need "
                    "additional support before the next examination. "
                    "This is an indicator, not a certain prediction."
                )

                if "Student" not in df.columns:
                    st.warning(
                        "Your CSV must contain a column named exactly 'Student'."
                    )
                else:
                    pass_mark = st.number_input(
                        "Enter minimum passing marks",
                        min_value=0.0,
                        max_value=100.0,
                        value=40.0,
                        step=1.0,
                    )

                    if st.button("🔍 Predict Students at Risk of Failing"):
                        if not api_key:
                            st.error(
                                "Groq API key not found. Check your .env file."
                            )
                        else:
                            try:
                                student_marks = numeric_df.copy()
                                student_marks.insert(
                                    0,
                                    "Student",
                                    df["Student"].fillna("Unknown").astype(str).values,
                                )
                                student_marks["Average"] = numeric_df.mean(axis=1)

                                at_risk = student_marks[
                                    student_marks["Average"] < pass_mark
                                ].copy()

                                st.subheader("⚠️ Students Needing Attention")

                                if at_risk.empty:
                                    st.success(
                                        "No students have an average below "
                                        "the selected passing threshold."
                                    )
                                else:
                                    st.warning(
                                        f"{len(at_risk)} student(s) have an "
                                        "average below the selected threshold."
                                    )
                                    st.dataframe(
                                        at_risk,
                                        use_container_width=True,
                                    )

                                # Show subjects below the threshold.
                                st.subheader("📚 Subject-wise Risk Analysis")
                                if at_risk.empty:
                                    st.write(
                                        "No students were flagged by the "
                                        "average-mark threshold."
                                    )
                                else:
                                    for _, student_row in at_risk.iterrows():
                                        below_threshold = [
                                            subject
                                            for subject in numeric_df.columns
                                            if pd.notna(student_row[subject])
                                            and student_row[subject] < pass_mark
                                        ]
                                        st.write(f"**{student_row['Student']}**")
                                        if below_threshold:
                                            st.write(
                                                "Subjects below passing marks: "
                                                + ", ".join(below_threshold)
                                            )
                                        else:
                                            st.write(
                                                "The student's average is below "
                                                "the threshold, although no "
                                                "individual subject is below it."
                                            )

                                # Ask Groq for recommendations based on marks.
                                client = Groq(api_key=api_key)
                                report_data = student_marks.to_string(index=False)

                                prompt = f"""
You are an educational support assistant.

Passing mark: {pass_mark}

Historical student marks:
{report_data}

Identify students who may need additional academic support before
the next examination.

For each flagged student:
1. State their name and average.
2. Explain their current performance using only the marks supplied.
3. Identify subjects below the passing mark.
4. Recommend specific practice or revision activities.

Also provide subject-wise remedial teaching recommendations.

These are preliminary indicators based on historical marks, not
certain predictions of future failure. Do not invent attendance,
behaviour, family, or other information that was not supplied.
"""

                                with st.spinner(
                                    "Groq AI is analyzing student performance..."
                                ):
                                    response = client.chat.completions.create(
                                        model="openai/gpt-oss-20b",
                                        messages=[
                                            {
                                                "role": "system",
                                                "content": (
                                                    "You are an educational "
                                                    "performance analyst."
                                                ),
                                            },
                                            {"role": "user", "content": prompt},
                                        ],
                                        max_completion_tokens=2000,
                                    )

                                st.subheader("🤖 AI Risk Analysis")
                                st.markdown(response.choices[0].message.content)

                            except Exception as e:
                                st.error(f"Risk analysis error: {e}")

    except pd.errors.EmptyDataError:
        st.error("The uploaded CSV file contains no readable data.")
    except pd.errors.ParserError as e:
        st.error(f"Could not parse the CSV file: {e}")
    except Exception as e:
        st.error(f"Error reading or processing the CSV file: {e}")

st.divider()
st.caption(
    "Student Performance Insight Assistant | "
    "Powered by Streamlit, Pandas and Groq AI"
)
