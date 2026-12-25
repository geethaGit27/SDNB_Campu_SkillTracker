
import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import date

st.title("👩‍🏫 Classroom Observation")
st.caption("Faculty Monitoring & Classroom Quality Assessment")

# DATABASE
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "campus_tracker.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


# CREATE TABLE
def initialize_table():

    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS classroom_observations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            staff_name TEXT NOT NULL,
            observation_date TEXT,
            department TEXT,
            subject TEXT,
            session_topic TEXT,
            comments TEXT,
            evaluation TEXT,
            action_required TEXT,
            follow_up_date TEXT
        )
    """)

    conn.commit()
    conn.close()


initialize_table()


# SAVE OBSERVATION
def save_observation(data):

    conn = get_connection()

    conn.execute("""
        INSERT INTO classroom_observations (
            staff_name,
            observation_date,
            department,
            subject,
            session_topic,
            comments,
            evaluation,
            action_required,
            follow_up_date
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()


# FETCH OBSERVATIONS
def get_observations():

    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT *
        FROM classroom_observations
        ORDER BY observation_date DESC, id DESC
    """, conn)

    conn.close()

    return df


# TABS
tab1, tab2, tab3 = st.tabs([
    "➕ New Observation",
    "📋 Observation History",
    "📊 Observation Summary"
])


# TAB 1
with tab1:

    st.subheader("Record Classroom Observation")

    with st.form("observation_form"):

        col1, col2 = st.columns(2)

        with col1:

            staff_name = st.text_input(
                "Staff Name",
                placeholder="Enter faculty name"
            )

            observation_date = st.date_input(
                "Observation Date",
                date.today()
            )

            department = st.selectbox(
                "Department",
                [
                    "B.Sc CS with AI",
                    "B.Sc DS and AI",
                    "B.Com Fintech and AI",
                    "BBA Digital Marketing and Business Analytics",
                    "BBA Fashion Management",
                    "BBA Airport and Airline Management",
                    "B.Sc Cloud Computing",
                    "B.Com Banking and Fintech"
                ]
            )

        with col2:

            subject = st.text_input("Subject")

            session_topic = st.text_input("Session Topic")

            evaluation = st.selectbox(
                "Overall Evaluation",
                [
                    "Satisfied",
                    "Needs Improvement",
                    "Unsatisfactory"
                ]
            )

        comments = st.text_area(
            "Observation Comments",
            placeholder="Mention teaching clarity, student engagement, interaction, pace, practical explanation, etc."
        )

        action_required = st.text_area(
            "Corrective Action / Suggestions"
        )

        follow_up_date = st.date_input(
            "Follow-up Date",
            value=None
        )

        submit = st.form_submit_button(
            "Save Observation",
            use_container_width=True
        )

        if submit:

            if not staff_name.strip() or not subject.strip():

                st.error("Staff name and subject are required.")

            else:

                save_observation((
                    staff_name.strip(),
                    str(observation_date),
                    department,
                    subject.strip(),
                    session_topic.strip(),
                    comments.strip(),
                    evaluation,
                    action_required.strip(),
                    str(follow_up_date) if follow_up_date else ""
                ))

                st.success("Observation saved successfully!")
                st.rerun()


# TAB 2
with tab2:

    st.subheader("Observation History")

    observations = get_observations()

    if not observations.empty:

        search = st.text_input(
            "Search Staff Name",
            key="observation_search"
        )

        if search:

            observations = observations[
                observations["staff_name"].str.contains(
                    search,
                    case=False,
                    na=False
                )
            ]

        st.dataframe(
            observations,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Observation Report",
            observations.to_csv(index=False).encode("utf-8"),
            "classroom_observations.csv",
            "text/csv"
        )

    else:

        st.info("No observations recorded yet.")


# TAB 3
with tab3:

    st.subheader("Observation Summary")

    observations = get_observations()

    if not observations.empty:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Observations",
            len(observations)
        )

        col2.metric(
            "Satisfied",
            len(observations[
                observations["evaluation"] == "Satisfied"
            ])
        )

        col3.metric(
            "Needs Improvement",
            len(observations[
                observations["evaluation"] == "Needs Improvement"
            ])
        )

        st.subheader("Department-wise Observations")

        summary = observations.groupby(
            "department"
        ).size().reset_index(name="Observation Count")

        st.bar_chart(
            summary.set_index("department")
        )

        st.subheader("Staff-wise Observations")

        staff_summary = observations.groupby(
            "staff_name"
        ).size().reset_index(name="Observation Count")

        st.dataframe(
            staff_summary,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info("No observation data available.")
