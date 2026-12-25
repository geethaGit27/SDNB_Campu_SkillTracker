
import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Department Management",
    page_icon="🏢",
    layout="wide"
)

# DATABASE CONFIGURATION
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "campus_tracker.db"


# DATABASE CONNECTION
def get_connection():
    return sqlite3.connect(DB_PATH)


# CREATE TABLE
def create_department_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department_name TEXT NOT NULL UNIQUE,
            department_code TEXT,
            status TEXT DEFAULT 'Active'
        )
    """)

    conn.commit()
    conn.close()


# ADD DEPARTMENT
def add_department(name, code):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO departments
            (department_name, department_code, status)
            VALUES (?, ?, 'Active')
        """, (name, code))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# FETCH DEPARTMENTS
def get_departments():
    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT * FROM departments
        ORDER BY id DESC
    """, conn)

    conn.close()
    return df


# UPDATE DEPARTMENT
def update_department(dept_id, name, code, status):
    conn = get_connection()

    conn.execute("""
        UPDATE departments
        SET department_name=?,
            department_code=?,
            status=?
        WHERE id=?
    """, (name, code, status, dept_id))

    conn.commit()
    conn.close()


# DELETE DEPARTMENT
def delete_department(dept_id):
    conn = get_connection()

    conn.execute(
        "DELETE FROM departments WHERE id=?",
        (dept_id,)
    )

    conn.commit()
    conn.close()


# INITIALIZE
create_department_table()


# PAGE HEADER
st.title("🏢 Department Management")
st.caption("Campus SkillTrack | FACEPrep Campus")

st.divider()


# ADD DEPARTMENT
st.subheader("➕ Add New Department")

with st.form("add_department_form"):

    col1, col2 = st.columns(2)

    with col1:
        department_name = st.text_input(
            "Department Name",
            placeholder="Enter department name"
        )

    with col2:
        department_code = st.text_input(
            "Department Code",
            placeholder="Example: BSC-CSAI"
        )

    submitted = st.form_submit_button(
        "Add Department",
        use_container_width=True
    )

    if submitted:

        if not department_name.strip():
            st.error("Please enter department name.")

        else:
            result = add_department(
                department_name.strip(),
                department_code.strip()
            )

            if result:
                st.success("Department added successfully!")
                st.rerun()

            else:
                st.error("This department already exists.")


st.divider()


# DISPLAY DEPARTMENTS
st.subheader("📋 Department List")

departments = get_departments()

if not departments.empty:

    st.metric(
        "Total Departments",
        len(departments)
    )

    st.dataframe(
        departments,
        use_container_width=True,
        hide_index=True
    )

else:
    st.info("No departments added yet.")


st.divider()


# EDIT DEPARTMENT
st.subheader("✏️ Edit Department")

if not departments.empty:

    department_options = {
        f"{row['department_name']} ({row['id']})": row['id']
        for _, row in departments.iterrows()
    }

    selected_department = st.selectbox(
        "Select Department",
        list(department_options.keys())
    )

    selected_id = department_options[selected_department]

    selected_row = departments[
        departments["id"] == selected_id
    ].iloc[0]

    with st.form("edit_department_form"):

        edit_name = st.text_input(
            "Department Name",
            value=selected_row["department_name"]
        )

        edit_code = st.text_input(
            "Department Code",
            value=selected_row["department_code"] or ""
        )

        edit_status = st.selectbox(
            "Status",
            ["Active", "Inactive"],
            index=0 if selected_row["status"] == "Active" else 1
        )

        update_button = st.form_submit_button(
            "Update Department",
            use_container_width=True
        )

        if update_button:

            if edit_name.strip():

                update_department(
                    selected_id,
                    edit_name.strip(),
                    edit_code.strip(),
                    edit_status
                )

                st.success("Department updated successfully!")
                st.rerun()

            else:
                st.error("Department name cannot be empty.")


st.divider()


# DELETE DEPARTMENT
st.subheader("🗑️ Delete Department")

if not departments.empty:

    delete_options = {
        f"{row['department_name']} ({row['id']})": row['id']
        for _, row in departments.iterrows()
    }

    delete_selection = st.selectbox(
        "Select Department to Delete",
        list(delete_options.keys()),
        key="delete_department"
    )

    delete_id = delete_options[delete_selection]

    confirm_delete = st.checkbox(
        "I confirm that I want to delete this department."
    )

    if st.button("Delete Department", type="primary"):

        if confirm_delete:

            delete_department(delete_id)

            st.success("Department deleted successfully!")
            st.rerun()

        else:
            st.warning("Please confirm before deleting.")
