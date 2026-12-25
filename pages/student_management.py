
import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path

st.title("🎓 Student Management")
st.caption("Campus SkillTrack | Student Database")

# DATABASE
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "campus_tracker.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


# CREATE TABLES
def initialize_tables():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department_name TEXT NOT NULL UNIQUE,
            department_code TEXT,
            status TEXT DEFAULT 'Active'
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            register_number TEXT UNIQUE NOT NULL,
            student_name TEXT NOT NULL,
            student_id TEXT,
            department_id INTEGER,
            academic_year TEXT,
            batch TEXT,
            section TEXT,
            status TEXT DEFAULT 'Active',
            FOREIGN KEY(department_id)
                REFERENCES departments(id)
        )
    """)

    conn.commit()
    conn.close()


initialize_tables()


# DEPARTMENT DATA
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


# ADD STUDENT
def add_student(data):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO students (
                register_number,
                student_name,
                student_id,
                department_id,
                academic_year,
                batch,
                section,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 'Active')
        """, data)

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# GET STUDENTS
def get_students():
    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT
            s.id,
            s.register_number,
            s.student_name,
            s.student_id,
            d.department_name,
            s.academic_year,
            s.batch,
            s.section,
            s.status
        FROM students s
        LEFT JOIN departments d
            ON s.department_id = d.id
        ORDER BY s.student_name
    """, conn)

    conn.close()
    return df


# UPDATE STUDENT
def update_student(student_id, name, batch, section, status):
    conn = get_connection()

    conn.execute("""
        UPDATE students
        SET student_name=?,
            batch=?,
            section=?,
            status=?
        WHERE id=?
    """, (name, batch, section, status, student_id))

    conn.commit()
    conn.close()


# DELETE STUDENT
def delete_student(student_id):
    conn = get_connection()

    conn.execute(
        "DELETE FROM students WHERE id=?",
        (student_id,)
    )

    conn.commit()
    conn.close()


# TABS
tab1, tab2, tab3, tab4 = st.tabs([
    "➕ Add Student",
    "📋 Student List",
    "📤 Excel Upload",
    "✏️ Manage Students"
])


# TAB 1 - ADD STUDENT
with tab1:

    st.subheader("Register New Student")

    departments = get_departments()

    if departments.empty:
        st.warning(
            "Please add departments in Department Management first."
        )

    else:

        with st.form("student_form"):

            col1, col2 = st.columns(2)

            with col1:
                register_number = st.text_input(
                    "Register Number"
                )

                student_name = st.text_input(
                    "Student Name"
                )

                student_id = st.text_input(
                    "Student ID"
                )

            with col2:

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

                section = st.text_input("Section")

            submit = st.form_submit_button(
                "Save Student",
                use_container_width=True
            )

            if submit:

                if not register_number.strip() or not student_name.strip():
                    st.error("Enter register number and student name.")

                else:

                    department_id = int(
                        departments.loc[
                            departments["department_name"] == department,
                            "id"
                        ].iloc[0]
                    )

                    result = add_student((
                        register_number.strip(),
                        student_name.strip(),
                        student_id.strip(),
                        department_id,
                        academic_year,
                        batch,
                        section.strip()
                    ))

                    if result:
                        st.success("Student registered successfully!")
                        st.rerun()
                    else:
                        st.error(
                            "Duplicate register number. Please check."
                        )


# TAB 2 - STUDENT LIST
with tab2:

    st.subheader("All Student Records")

    students = get_students()

    st.metric("Total Students", len(students))

    if not students.empty:

        search = st.text_input(
            "Search by Register Number or Student Name"
        )

        if search:
            students = students[
                students["register_number"].str.contains(
                    search, case=False, na=False
                )
                |
                students["student_name"].str.contains(
                    search, case=False, na=False
                )
            ]

        st.dataframe(
            students,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Student Records",
            students.to_csv(index=False).encode("utf-8"),
            "student_records.csv",
            "text/csv"
        )

    else:
        st.info("No student records available.")


# TAB 3 - EXCEL UPLOAD
with tab3:

    st.subheader("Bulk Student Upload")

    st.write(
        "Upload an Excel file containing student details."
    )

    st.caption(
        "Required columns: register_number, student_name, "
        "student_id, department_name, academic_year, batch, section"
    )

    uploaded_file = st.file_uploader(
        "Upload Student Excel File",
        type=["xlsx"]
    )

    if uploaded_file:

        excel_df = pd.read_excel(uploaded_file)

        st.write("Preview:")
        st.dataframe(excel_df, use_container_width=True)

        if st.button("Import Students"):

            required = [
                "register_number",
                "student_name",
                "department_name",
                "academic_year",
                "batch"
            ]

            missing = [
                col for col in required
                if col not in excel_df.columns
            ]

            if missing:
                st.error(f"Missing columns: {missing}")

            else:
                departments = get_departments()

                department_map = dict(
                    zip(
                        departments["department_name"],
                        departments["id"]
                    )
                )

                success_count = 0
                failed_count = 0

                for _, row in excel_df.iterrows():

                    dept_id = department_map.get(
                        str(row["department_name"]).strip()
                    )

                    if not dept_id:
                        failed_count += 1
                        continue

                    data = (
                        str(row["register_number"]).strip(),
                        str(row["student_name"]).strip(),
                        str(row.get("student_id", "")),
                        int(dept_id),
                        str(row["academic_year"]),
                        str(row["batch"]),
                        str(row.get("section", ""))
                    )

                    if add_student(data):
                        success_count += 1
                    else:
                        failed_count += 1

                st.success(
                    f"Successfully imported: {success_count}"
                )

                st.warning(
                    f"Skipped or failed records: {failed_count}"
                )

                st.rerun()


# TAB 4 - MANAGE STUDENTS
with tab4:

    st.subheader("Edit or Delete Student")

    students = get_students()

    if not students.empty:

        student_options = {
            f"{row['register_number']} - {row['student_name']}":
            row["id"]
            for _, row in students.iterrows()
        }

        selected = st.selectbox(
            "Select Student",
            list(student_options.keys())
        )

        selected_id = student_options[selected]

        student = students[
            students["id"] == selected_id
        ].iloc[0]

        with st.form("edit_student_form"):

            name = st.text_input(
                "Student Name",
                value=student["student_name"]
            )

            batch = st.text_input(
                "Batch",
                value=student["batch"]
            )

            section = st.text_input(
                "Section",
                value=student["section"] or ""
            )

            status = st.selectbox(
                "Status",
                ["Active", "Inactive"],
                index=0 if student["status"] == "Active" else 1
            )

            update = st.form_submit_button("Update Student")

            if update:

                if name.strip():

                    update_student(
                        selected_id,
                        name.strip(),
                        batch.strip(),
                        section.strip(),
                        status
                    )

                    st.success("Student updated successfully!")
                    st.rerun()

                else:
                    st.error("Student name cannot be empty.")

        st.divider()

        confirm = st.checkbox(
            "Confirm student deletion",
            key="confirm_student_delete"
        )

        if st.button("Delete Student", type="primary"):

            if confirm:
                delete_student(selected_id)
                st.success("Student deleted!")
                st.rerun()
            else:
                st.warning("Please confirm deletion.")

    else:
        st.info("No students available.")
