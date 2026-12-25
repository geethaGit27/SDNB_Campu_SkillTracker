
import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import date, timedelta

st.set_page_config(
    page_title="Weekly Reports",
    page_icon="📊",
    layout="wide"
)

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "campus_tracker.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def read_table(table_name):
    allowed_tables = {
        "weekly_updates",
        "skills",
        "departments",
        "mentor_tracking"
    }

    if table_name not in allowed_tables:
        return pd.DataFrame()

    with get_connection() as conn:
        try:
            return pd.read_sql_query(
                f"SELECT * FROM {table_name}", conn
            )
        except Exception:
            return pd.DataFrame()


st.title("📊 Weekly Reports")
st.caption("Weekly monitoring of departments, skills and mentor activities.")

# Date selection
today = date.today()
default_start = today - timedelta(days=today.weekday())

col1, col2 = st.columns(2)

with col1:
    week_start = st.date_input(
        "Week Starting",
        value=default_start
    )

with col2:
    week_end = st.date_input(
        "Week Ending",
        value=week_start + timedelta(days=6)
    )

if week_end < week_start:
    st.error("Week ending date cannot be before the starting date.")
    st.stop()

st.divider()

# Load data
weekly = read_table("weekly_updates")
skills = read_table("skills")
departments = read_table("departments")
mentors = read_table("mentor_tracking")

# -----------------------------
# Weekly skill report
# -----------------------------

st.subheader("1. Skill Completion Report")

if not weekly.empty:

    weekly["week_start"] = pd.to_datetime(
        weekly["week_start"], errors="coerce"
    ).dt.date

    report = weekly[
        (weekly["week_start"] >= week_start) &
        (weekly["week_start"] <= week_end)
    ].copy()

    if not report.empty:

        if not skills.empty and "id" in skills.columns:
            skill_columns = ["id", "skill_name"]

            if "department_id" in skills.columns:
                skill_columns.append("department_id")

            report = report.merge(
                skills[skill_columns],
                left_on="skill_id",
                right_on="id",
                how="left"
            )

        else:
            report["skill_name"] = "Unknown"

        if (
            not departments.empty
            and "department_id" in report.columns
            and "id" in departments.columns
        ):
            report = report.merge(
                departments[["id", "department_name"]],
                left_on="department_id",
                right_on="id",
                how="left"
            )
        else:
            report["department_name"] = "Not Available"

        planned = pd.to_numeric(
            report["target_sessions"], errors="coerce"
        ).fillna(0).sum()

        completed = pd.to_numeric(
            report["completed_sessions"], errors="coerce"
        ).fillna(0).sum()

        percentage = (
            completed / planned * 100 if planned > 0 else 0
        )

        a, b, c = st.columns(3)
        a.metric("Planned Sessions", int(planned))
        b.metric("Completed Sessions", int(completed))
        c.metric("Completion Rate", f"{percentage:.1f}%")

        st.progress(min(percentage / 100, 1.0))

        display_columns = [
            col for col in [
                "department_name",
                "skill_name",
                "week_start",
                "target_sessions",
                "completed_sessions",
                "completion_status",
                "remarks"
            ]
            if col in report.columns
        ]

        st.dataframe(
            report[display_columns],
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Weekly Skill Report",
            data=report.to_csv(index=False).encode("utf-8"),
            file_name="weekly_skill_report.csv",
            mime="text/csv"
        )

    else:
        st.info("No skill updates found for the selected week.")

else:
    st.info("Weekly skill update records are not available yet.")

st.divider()

# -----------------------------
# Mentor report
# -----------------------------

st.subheader("2. Mentor Performance Report")

if not mentors.empty:

    mentors["created_at"] = pd.to_datetime(
        mentors["created_at"], errors="coerce"
    )

    mentor_report = mentors[
        (mentors["created_at"].dt.date >= week_start) &
        (mentors["created_at"].dt.date <= week_end)
    ].copy()

    if not mentor_report.empty:

        mentor_summary = (
            mentor_report.groupby("mentor_name", as_index=False)
            .agg(
                Students_Handled=("students_handled", "sum"),
                Sessions_Planned=("sessions_planned", "sum"),
                Sessions_Completed=("sessions_completed", "sum")
            )
        )

        st.dataframe(
            mentor_summary,
            use_container_width=True,
            hide_index=True
        )

        st.bar_chart(
            mentor_summary.set_index("mentor_name")[
                ["Sessions_Planned", "Sessions_Completed"]
            ]
        )

    else:
        st.info("No mentor updates recorded during this week.")

else:
    st.info("Mentor tracking records are not available yet.")

st.divider()

# -----------------------------
# Department overview
# -----------------------------

st.subheader("3. Department Overview")

if not departments.empty:

    department_column = (
        "department_name"
        if "department_name" in departments.columns
        else None
    )

    if department_column:
        st.dataframe(
            departments[[department_column]],
            use_container_width=True,
            hide_index=True
        )

else:
    st.info("Department records are not available.")

st.divider()

# -----------------------------
# Excel export
# -----------------------------

st.subheader("4. Download Combined Weekly Report")

if st.button("Generate Excel Report"):

    output = "weekly_campus_report.xlsx"

    with pd.ExcelWriter(output, engine="openpyxl") as writer:

        if not weekly.empty:
            weekly.to_excel(
                writer,
                sheet_name="All Skill Updates",
                index=False
            )

        if not mentors.empty:
            mentors.to_excel(
                writer,
                sheet_name="All Mentor Updates",
                index=False
            )

        if not departments.empty:
            departments.to_excel(
                writer,
                sheet_name="Departments",
                index=False
            )

    with open(output, "rb") as file:
        st.download_button(
            "Download Excel Report",
            data=file.read(),
            file_name="Campus_Weekly_Report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
