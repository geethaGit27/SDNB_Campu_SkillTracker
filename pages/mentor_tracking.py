
import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import date

st.set_page_config(page_title="Mentor Tracking", page_icon="👩‍🏫", layout="wide")

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "campus_tracker.db"
DB_PATH.parent.mkdir(exist_ok=True)


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS mentor_tracking (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mentor_name TEXT NOT NULL,
                department TEXT,
                batch TEXT,
                skill_name TEXT,
                students_handled INTEGER DEFAULT 0,
                sessions_planned INTEGER DEFAULT 0,
                sessions_completed INTEGER DEFAULT 0,
                progress_status TEXT,
                remarks TEXT,
                follow_up_date TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def load_records():
    with get_connection() as conn:
        return pd.read_sql_query(
            "SELECT * FROM mentor_tracking ORDER BY id DESC", conn
        )


initialize_table()

st.title("👩‍🏫 Mentor Tracking")
st.caption("Monitor mentor-wise assignments, sessions and student progress.")

# -------------------------
# Add mentor tracking record
# -------------------------

st.subheader("Add Mentor Update")

departments = [
    "B.Sc CS with AI",
    "B.Sc DS and AI",
    "B.Com Fintech and AI",
    "BBA Digital Marketing and Business Analytics",
    "BBA Fashion Management",
    "BBA Airport and Airline Management",
    "B.Sc Cloud Computing",
    "B.Com Banking and Fintech"
]

batches = ["2024–2027", "2025–2028", "2026–2029"]

with st.form("mentor_form"):

    col1, col2 = st.columns(2)

    with col1:
        mentor_name = st.text_input("Mentor Name")
        department = st.selectbox("Department", departments)
        batch = st.selectbox("Batch", batches)
        skill_name = st.text_input("Skill / Subject")

    with col2:
        students_handled = st.number_input(
            "Students Handled", min_value=0, step=1
        )
        sessions_planned = st.number_input(
            "Sessions Planned", min_value=0, step=1
        )
        sessions_completed = st.number_input(
            "Sessions Completed", min_value=0, step=1
        )
        progress_status = st.selectbox(
            "Progress Status",
            ["Not Started", "In Progress", "Completed", "Needs Attention"]
        )

    remarks = st.text_area("Mentor Remarks")
    follow_up_date = st.date_input("Follow-up Date")

    submitted = st.form_submit_button("Save Mentor Update")

    if submitted:
        if not mentor_name.strip():
            st.error("Please enter the mentor name.")
        elif sessions_completed > sessions_planned:
            st.error("Completed sessions cannot exceed planned sessions.")
        else:
            with get_connection() as conn:
                conn.execute("""
                    INSERT INTO mentor_tracking (
                        mentor_name, department, batch, skill_name,
                        students_handled, sessions_planned,
                        sessions_completed, progress_status,
                        remarks, follow_up_date
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    mentor_name.strip(),
                    department,
                    batch,
                    skill_name.strip(),
                    students_handled,
                    sessions_planned,
                    sessions_completed,
                    progress_status,
                    remarks,
                    str(follow_up_date)
                ))

            st.success("Mentor update saved successfully.")
            st.rerun()

st.divider()

# -------------------------
# Dashboard
# -------------------------

df = load_records()

st.subheader("Mentor Overview")

if not df.empty:

    total_updates = len(df)
    total_mentors = df["mentor_name"].nunique()
    total_students = int(df["students_handled"].sum())
    total_sessions = int(df["sessions_completed"].sum())

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Mentors", total_mentors)
    c2.metric("Total Updates", total_updates)
    c3.metric("Students Handled", total_students)
    c4.metric("Sessions Completed", total_sessions)

    st.divider()

    # Filters
    st.subheader("Mentor Records")

    f1, f2 = st.columns(2)

    with f1:
        selected_department = st.selectbox(
            "Filter by Department",
            ["All"] + sorted(df["department"].dropna().unique().tolist())
        )

    with f2:
        selected_batch = st.selectbox(
            "Filter by Batch",
            ["All"] + sorted(df["batch"].dropna().unique().tolist())
        )

    filtered = df.copy()

    if selected_department != "All":
        filtered = filtered[
            filtered["department"] == selected_department
        ]

    if selected_batch != "All":
        filtered = filtered[
            filtered["batch"] == selected_batch
        ]

    display_columns = [
        "mentor_name",
        "department",
        "batch",
        "skill_name",
        "students_handled",
        "sessions_planned",
        "sessions_completed",
        "progress_status",
        "remarks",
        "follow_up_date"
    ]

    st.dataframe(
        filtered[display_columns],
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Mentor-wise Session Summary")

    summary = (
        filtered.groupby("mentor_name", as_index=False)
        .agg(
            Students=("students_handled", "sum"),
            Planned=("sessions_planned", "sum"),
            Completed=("sessions_completed", "sum")
        )
    )

    st.dataframe(summary, use_container_width=True, hide_index=True)

    if not summary.empty:
        st.bar_chart(
            summary.set_index("mentor_name")[["Planned", "Completed"]]
        )

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Mentor Report (CSV)",
        data=csv,
        file_name="mentor_tracking_report.csv",
        mime="text/csv"
    )

else:
    st.info("No mentor updates added yet. Add your first update above.")
