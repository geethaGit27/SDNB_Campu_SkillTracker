
import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

st.title("💻 Skill Management")
st.caption("Department-wise Skill Development Tracking")

# DATABASE
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "campus_tracker.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


# INITIALIZE TABLES
def initialize_tables():

    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_name TEXT NOT NULL,
            category TEXT,
            department_id INTEGER,
            academic_year TEXT,
            batch TEXT,
            sessions_per_week INTEGER DEFAULT 1,
            status TEXT DEFAULT 'Active',
            UNIQUE(skill_name, department_id, academic_year, batch)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS skill_assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_id INTEGER,
            mentor_name TEXT,
            assigned_date TEXT,
            FOREIGN KEY(skill_id) REFERENCES skills(id)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS weekly_updates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            skill_id INTEGER,
            week_start TEXT,
            target_sessions INTEGER DEFAULT 0,
            completed_sessions INTEGER DEFAULT 0,
            completion_status TEXT,
            remarks TEXT,
            FOREIGN KEY(skill_id) REFERENCES skills(id)
        )
    """)

    conn.commit()
    conn.close()


initialize_tables()


# DEPARTMENTS
def get_departments():

    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT id, department_name
        FROM departments
        WHERE status='Active'
        ORDER BY department_name
    """, conn)

    conn.close()
    return df


# ADD SKILL
def add_skill(data):

    conn = get_connection()

    try:

        conn.execute("""
            INSERT INTO skills (
                skill_name,
                category,
                department_id,
                academic_year,
                batch,
                sessions_per_week
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, data)

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# FETCH SKILLS
def get_skills():

    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT
            s.id,
            s.skill_name,
            s.category,
            d.department_name,
            s.academic_year,
            s.batch,
            s.sessions_per_week,
            s.status
        FROM skills s
        LEFT JOIN departments d
            ON s.department_id = d.id
        ORDER BY d.department_name, s.skill_name
    """, conn)

    conn.close()
    return df


# ADD WEEKLY UPDATE
def add_weekly_update(data):

    conn = get_connection()

    conn.execute("""
        INSERT INTO weekly_updates (
            skill_id,
            week_start,
            target_sessions,
            completed_sessions,
            completion_status,
            remarks
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, data)

    conn.commit()
    conn.close()


# TABS
tab1, tab2, tab3 = st.tabs([
    "➕ Add Skill",
    "📋 Skill List",
    "📅 Weekly Tracking"
])


# TAB 1
with tab1:

    st.subheader("Create Skill Assignment")

    departments = get_departments()

    if departments.empty:

        st.warning(
            "Please add departments first."
        )

    else:

        with st.form("skill_form"):

            skill_name = st.text_input(
                "Skill / Subject Name"
            )

            category = st.selectbox(
                "Category",
                [
                    "Technical",
                    "Aptitude",
                    "Communication",
                    "Placement",
                    "Certification",
                    "Project"
                ]
            )

            department = st.selectbox(
                "Department",
                departments["department_name"].tolist()
            )

            academic_year = st.selectbox(
                "Academic Year",
                ["I Year", "II Year", "III Year"]
            )

            batch = st.selectbox(
                "Batch",
                ["2024-2027", "2025-2028", "2026-2029"]
            )

            sessions = st.number_input(
                "Sessions per Week",
                min_value=1,
                max_value=10,
                value=1
            )

            submit = st.form_submit_button(
                "Save Skill",
                use_container_width=True
            )

            if submit:

                if not skill_name.strip():

                    st.error("Enter skill name.")

                else:

                    department_id = int(
                        departments.loc[
                            departments["department_name"] == department,
                            "id"
                        ].iloc[0]
                    )

                    result = add_skill((
                        skill_name.strip(),
                        category,
                        department_id,
                        academic_year,
                        batch,
                        sessions
                    ))

                    if result:
                        st.success("Skill added successfully!")
                        st.rerun()
                    else:
                        st.error("This skill assignment already exists.")


# TAB 2
with tab2:

    st.subheader("All Skill Assignments")

    skills = get_skills()

    st.metric("Total Skill Assignments", len(skills))

    if not skills.empty:

        st.dataframe(
            skills,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Skills CSV",
            skills.to_csv(index=False).encode("utf-8"),
            "skill_assignments.csv",
            "text/csv"
        )

    else:

        st.info("No skills added yet.")


# TAB 3
with tab3:

    st.subheader("Weekly Skill Progress")

    skills = get_skills()

    if skills.empty:

        st.warning("Add skills before updating weekly progress.")

    else:

        skill_options = {
            f"{row['skill_name']} - {row['department_name']} - {row['batch']}":
            row["id"]
            for _, row in skills.iterrows()
        }

        selected_skill = st.selectbox(
            "Select Skill Assignment",
            list(skill_options.keys())
        )

        skill_id = skill_options[selected_skill]

        with st.form("weekly_update_form"):

            week_start = st.date_input(
                "Week Starting"
            )

            target = st.number_input(
                "Target Sessions",
                min_value=0,
                value=3
            )

            completed = st.number_input(
                "Completed Sessions",
                min_value=0,
                value=0
            )

            status = st.selectbox(
                "Status",
                [
                    "Not Started",
                    "In Progress",
                    "Complete",
                    "Incomplete",
                    "Redo"
                ]
            )

            remarks = st.text_area("Mentor Remarks")

            save = st.form_submit_button(
                "Save Weekly Update"
            )

            if save:

                if completed > target:
                    st.error("Completed sessions cannot exceed target.")
                else:

                    add_weekly_update((
                        skill_id,
                        str(week_start),
                        target,
                        completed,
                        status,
                        remarks
                    ))

                    st.success("Weekly progress saved!")
                    st.rerun()
