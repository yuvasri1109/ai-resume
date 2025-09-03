import streamlit as st
import requests
import pandas as pd
from io import BytesIO
import uuid

# Backend URL
BACKEND_URL = "http://localhost:8000"  # Change when deployed

st.set_page_config(page_title="Resume Screening Agent", layout="wide")
st.title("📄 Intelligent Resume Screening Agent")

# === Generate unique screening session ID ===
if "screening_id" not in st.session_state:
    st.session_state["screening_id"] = str(uuid.uuid4())

# === Upload Job Description ===
st.subheader("Upload Job Description")
jd_text = st.text_area("Paste the Job Description here:", height=200)

# === Upload Resumes ===
st.subheader("Upload Resumes (PDF only)")
resume_files = st.file_uploader("Upload PDF resumes", type="pdf", accept_multiple_files=True)

# === Process Resumes ===
if st.button("🚀 Start Screening"):
    if not jd_text:
        st.error("Please provide a Job Description")
    elif not resume_files:
        st.error("Please upload resumes")
    else:
        with st.spinner("Processing resumes..."):
            files = [("resumes", (f.name, f, f.type)) for f in resume_files]
            data = {
                "job_description": jd_text,
                "screening_id": st.session_state["screening_id"],  # ✅ send session ID
            }
            response = requests.post(f"{BACKEND_URL}/upload", data=data, files=files)

        if response.status_code == 200:
            st.success("✅ Resumes processed successfully!")
        else:
            st.error(f"Error: {response.text}")

# === Show Ranked Candidates ===
if st.button("📊 Show Ranked Candidates"):
    response = requests.get(
        f"{BACKEND_URL}/candidates", 
        params={"screening_id": st.session_state["screening_id"]}
    )
    if response.status_code == 200:
        candidates = response.json()
        if candidates:
            df = pd.DataFrame(candidates)

            st.subheader("Final Screening Results")
            st.dataframe(df)

            # Download results as CSV
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button("Download CSV", data=csv, file_name="results.csv", mime="text/csv")

            # Download results as Excel
            buffer = BytesIO()
            df.to_excel(buffer, index=False)
            st.download_button(
                label="Download Excel",
                data=buffer,
                file_name="results.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        else:
            st.warning("⚠️ No candidates found for this screening.")
    else:
        st.error("⚠️ Failed to fetch candidates")

# === Recruiter Feedback ===
st.subheader("💬 Recruiter Feedback")
feedback = st.text_area("Enter feedback on candidate ranking:")

if st.button("Submit Feedback"):
    if feedback.strip():
        response = requests.post(f"{BACKEND_URL}/feedback", json={
            "feedback": feedback,
            "screening_id": st.session_state["screening_id"]
        })
        if response.status_code == 200:
            st.success("✅ Feedback submitted successfully!")
        else:
            st.error("⚠️ Failed to submit feedback")
    else:
        st.warning("Please enter some feedback before submitting")

# === View History ===
st.subheader("📜 Screening History")
if st.button("🔍 View Past Screenings"):
    response = requests.get(f"{BACKEND_URL}/history")  # ✅ corrected endpoint
    if response.status_code == 200:
        history = response.json()
        if history:
            for record in history:
                with st.expander(f"🗂 Screening ID: {record['screening_id']}"):
                    st.markdown(f"**📝 Job Description:**\n{record['job_description']}")

                    if "candidates" in record and record["candidates"]:
                        df = pd.DataFrame(record["candidates"])
                        st.dataframe(df)

                        # Show extra details per candidate
                        for candidate in record["candidates"]:
                            st.markdown("---")
                            st.markdown(f"📄 **Resume File:** {candidate.get('filename', 'N/A')}")
                            st.markdown(f"💼 **Role:** {candidate.get('role', 'N/A')}")
                            st.markdown(f"📊 **Score:** {candidate.get('score', 'N/A')}")
                            st.markdown(f"📝 **Reason:** {candidate.get('reason', 'N/A')}")
                            st.markdown(f"✅ **Selected:** {'Yes' if candidate.get('selected') else 'No'}")
                            st.markdown(f"🔎 **Decision Explanation:** {candidate.get('decision_explanation', 'N/A')}")
        else:
            st.info("No past screenings available.")
    else:
        st.error("⚠️ Failed to fetch history")

# === Start a New Screening Session ===
if st.button("🆕 Start New Screening Session"):
    st.session_state["screening_id"] = str(uuid.uuid4())
    st.success("Started a new screening session. Upload resumes again!")
