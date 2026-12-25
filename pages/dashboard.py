
import streamlit as st

st.title("🎓 Campus SkillTrack")

st.subheader(
    "Campus Skill Development Management System"
)

st.divider()

col1, col2, col3, col4 = st.columns(4)

col1.metric("Departments", "8")
col2.metric("Skill Trackers", "32+")
col3.metric("Academic Batches", "3")
col4.metric("Tracking", "Weekly")

st.divider()

st.subheader("🏢 Departments")

departments = [
    "B.Sc Computer Science with AI",
    "B.Sc Data Science and AI",
    "B.Com Fintech and AI",
    "BBA Digital Marketing and Business Analytics",
    "BBA Fashion Management",
    "BBA Airport and Airline Management",
    "B.Sc Cloud Computing",
    "B.Com Banking and Fintech"
]

st.dataframe(
    {"Department Name": departments},
    use_container_width=True,
    hide_index=True
)

st.divider()

st.subheader("📊 Campus Management")

col1, col2 = st.columns(2)

with col1:
    st.info("🎓 Student Management")
    st.info("💻 Skill Management")
    st.info("📋 Mentor Tracking")

with col2:
    st.info("📊 Marks Entry")
    st.info("👩‍🏫 Classroom Observation")
    st.info("📈 Weekly Reports")

st.caption(
    "FACEPrep Campus | SDNB Vaishnav College for Women"
)
