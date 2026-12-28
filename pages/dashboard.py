
import streamlit as st
from pathlib import Path
import pandas as pd

from database import (
    get_table_count,
    get_all_records
)


# --------------------------------------------------
# PAGE CONTENT
# --------------------------------------------------

st.title("🎓 CampusSkill Tracker")
st.caption("Centralised Skill Development Monitoring & Management System")

st.divider()


# --------------------------------------------------
# USER INFORMATION
# --------------------------------------------------

profile = st.session_state.get("user_profile")

if not profile:
    st.warning("Please log in to access the dashboard.")
    st.stop()

user_name = profile.get("display_name") or "User"
user_email = profile.get("email") or ""
user_role = profile.get("role", "mentor").upper()

st.markdown(f"### Welcome, {user_name} 👋")
st.caption(f"{user_email}  |  Role: {user_role}")

st.divider()


# --------------------------------------------------
# DASHBOARD METRICS
# --------------------------------------------------

departments_count = get_table_count("departments")
students_count = get_table_count("students")
skills_count = get_table_count("skills")
faculty_count = get_table_count("profiles")
weekly_updates_count = get_table_count("weekly_updates")

# Display unavailable counts as N/A rather than incorrectly showing zero.
def metric_value(value):
    return value if value is not None else "N/A"


st.subheader("Campus Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Departments",
        metric_value(departments_count)
    )

with col2:
    st.metric(
        "Students",
        metric_value(students_count)
    )

with col3:
    st.metric(
        "Skills / Subjects",
        metric_value(skills_count)
    )

col4, col5 = st.columns(2)

with col4:
    st.metric(
        "Faculty Accounts",
        metric_value(faculty_count)
    )

with col5:
    st.metric(
        "Weekly Updates",
        metric_value(weekly_updates_count)
    )


# --------------------------------------------------
# DEPARTMENT OVERVIEW
# --------------------------------------------------

st.divider()
st.subheader("Department Overview")

departments = get_all_records("departments")

if departments:
    department_df = pd.DataFrame(departments)

    # Display only available, useful columns.
    preferred_columns = [
        "id",
        "name",
        "department_name",
        "code"
    ]

    display_columns = [
        column for column in preferred_columns
        if column in department_df.columns
    ]

    if display_columns:
        st.dataframe(
            department_df[display_columns],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.dataframe(
            department_df,
            use_container_width=True,
            hide_index=True
        )

else:
    st.info(
        "No departments are available yet, or your account "
        "does not have permission to view them."
    )


# --------------------------------------------------
# RECENT WEEKLY UPDATES
# --------------------------------------------------

st.divider()
st.subheader("Recent Weekly Updates")

weekly_updates = get_all_records("weekly_updates")

if weekly_updates:
    updates_df = pd.DataFrame(weekly_updates)

    # Select available columns only.
    preferred_columns = [
        "created_at",
        "week",
        "department",
        "department_id",
        "skill",
        "subject",
        "planned",
        "completed",
        "pending",
        "students_covered",
        "remarks"
    ]

    display_columns = [
        column for column in preferred_columns
        if column in updates_df.columns
    ]

    if display_columns:
        st.dataframe(
            updates_df[display_columns].head(10),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.dataframe(
            updates_df.head(10),
            use_container_width=True,
            hide_index=True
        )

else:
    st.info("No weekly updates have been submitted yet.")


# --------------------------------------------------
# QUICK ACCESS
# --------------------------------------------------

st.divider()
st.subheader("Your Workspace")

if user_role == "ADMIN":
    st.markdown("""
    - Manage departments and student records.
    - Approve faculty registrations.
    - Monitor skills, marks and weekly reports.
    - Review classroom observations.
    """)

else:
    st.markdown("""
    - View assigned student and skill information.
    - Update marks and student progress.
    - Submit weekly progress reports.
    - Review classroom observations.
    """)

st.caption("CampusSkill Tracker | FACEPrep Campus")
