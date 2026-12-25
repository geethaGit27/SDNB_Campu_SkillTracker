
import streamlit as st
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import date

st.title("📊 Marks Entry")
st.caption("Student Assessment and Performance Management")

# DATABASE
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "campus_tracker.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


# INITIALIZE TABLE
def initialize_marks_table():

    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS marks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            assessment_name TEXT NOT NULL,
            subject TEXT,
            assessment_date TEXT,
            maximum_marks REAL DEFAULT 100,
            marks_obtained REAL,
            remarks TEXT,
            UNIQUE(student_id, assessment_name, subject)
        )
    """)

    conn.commit()
    conn.close()


initialize_marks_table()


# FETCH DEPARTMENTS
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


# FETCH STUDENTS
def get_students(department_id, batch):

    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT
            id,
            register_number,
            student_name,
            batch
        FROM students
        WHERE department_id=?
        AND batch=?
        AND status='Active'
        ORDER BY student_name
    """, conn, params=(department_id, batch))

    conn.close()
    return df


# SAVE MARKS
def save_marks(student_id, assessment, subject,
               assessment_date, maximum, marks, remarks):

    conn = get_connection()

    conn.execute("""
        INSERT INTO marks (
            student_id,
            assessment_name,
            subject,
            assessment_date,
            maximum_marks,
            marks_obtained,
            remarks
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)

        ON CONFLICT(student_id, assessment_name, subject)
        DO UPDATE SET
            assessment_date=excluded.assessment_date,
            maximum_marks=excluded.maximum_marks,
            marks_obtained=excluded.marks_obtained,
            remarks=excluded.remarks
    """, (
        student_id,
        assessment,
        subject,
        assessment_date,
        maximum,
        marks,
        remarks
    ))

    conn.commit()
    conn.close()


# FETCH EXISTING MARKS
def get_existing_marks(assessment, subject):

    conn = get_connection()

    df = pd.read_sql_query("""
        SELECT student_id, marks_obtained, remarks
        FROM marks
        WHERE assessment_name=? AND subject=?
    """, conn, params=(assessment, subject))

    conn.close()
    return df


# TABS
tab1, tab2, tab3 = st.tabs([
    "✍️ Manual Marks Entry",
    "📤 Excel Upload",
    "📈 Marks Report"
])


# TAB 1 - MANUAL ENTRY
with tab1:

    st.subheader("Manual Marks Entry")

    departments = get_departments()

    if departments.empty:

        st.warning("Please add departments first.")

    else:

        col1, col2 = st.columns(2)

        with col1:

            department = st.selectbox(
                "Department",
                departments["department_name"].tolist()
            )

            batch = st.selectbox(
                "Batch",
                ["2024-2027", "2025-2028", "2026-2029"]
            )

            assessment = st.text_input(
                "Assessment Name",
                "CAT I"
            )

        with col2:

            subject = st.text_input(
                "Subject / Skill",
                "Advanced Aptitude"
            )

            assessment_date = st.date_input(
                "Assessment Date",
                date.today()
            )

            maximum = st.number_input(
                "Maximum Marks",
                min_value=1.0,
                value=100.0
            )

        department_id = int(
            departments.loc[
                departments["department_name"] == department,
                "id"
            ].iloc[0]
        )

        students = get_students(department_id, batch)

        if students.empty:

            st.info("No active students found for this department and batch.")

        else:

            existing = get_existing_marks(assessment, subject)

            existing_map = existing.set_index(
                "student_id"
            ).to_dict("index") if not existing.empty else {}

            marks_data = students.copy()

            marks_data["Marks"] = marks_data["id"].apply(
                lambda sid: existing_map.get(sid, {}).get(
                    "marks_obtained", 0.0
                )
            )

            marks_data["Remarks"] = marks_data["id"].apply(
                lambda sid: existing_map.get(sid, {}).get(
                    "remarks", ""
                ) or ""
            )

            st.write("Enter marks for all students below.")

            edited_df = st.data_editor(
                marks_data[
                    [
                        "id",
                        "register_number",
                        "student_name",
                        "Marks",
                        "Remarks"
                    ]
                ],
                hide_index=True,
                use_container_width=True,
                disabled=[
                    "id",
                    "register_number",
                    "student_name"
                ],
                column_config={
                    "Marks": st.column_config.NumberColumn(
                        "Marks Obtained",
                        min_value=0,
                        max_value=maximum,
                        step=0.5
                    ),
                    "Remarks": st.column_config.TextColumn(
                        "Remarks"
                    )
                },
                key="marks_editor"
            )

            if st.button(
                "💾 Save All Marks",
                use_container_width=True
            ):

                if not assessment.strip() or not subject.strip():

                    st.error("Enter assessment and subject.")

                elif (
                    edited_df["Marks"].isna().any()
                    or (edited_df["Marks"] < 0).any()
                    or (edited_df["Marks"] > maximum).any()
                ):

                    st.error(
                        "Please enter valid marks for all students."
                    )

                else:

                    for _, row in edited_df.iterrows():

                        save_marks(
                            int(row["id"]),
                            assessment.strip(),
                            subject.strip(),
                            str(assessment_date),
                            maximum,
                            float(row["Marks"]),
                            str(row["Remarks"])
                        )

                    st.success("All student marks saved successfully!")
                    st.rerun()


# TAB 2 - EXCEL UPLOAD
with tab2:

    st.subheader("Bulk Marks Upload")

    st.write("Excel file must contain these columns:")

    st.code(
        "register_number, marks_obtained, remarks"
    )

    assessment_excel = st.text_input(
        "Assessment Name",
        "CAT I",
        key="excel_assessment"
    )

    subject_excel = st.text_input(
        "Subject",
        "Advanced Aptitude",
        key="excel_subject"
    )

    date_excel = st.date_input(
        "Assessment Date",
        date.today(),
        key="excel_date"
    )

    max_excel = st.number_input(
        "Maximum Marks",
        min_value=1.0,
        value=100.0,
        key="excel_max"
    )

    excel_file = st.file_uploader(
        "Upload Marks Excel",
        type=["xlsx"],
        key="marks_upload"
    )

    if excel_file:

        excel_df = pd.read_excel(excel_file)

        st.write("Excel Preview")
        st.dataframe(excel_df, use_container_width=True)

        if st.button("Import Marks"):

            required = [
                "register_number",
                "marks_obtained"
            ]

            missing = [
                col for col in required
                if col not in excel_df.columns
            ]

            if missing:

                st.error(f"Missing columns: {missing}")

            else:

                conn = get_connection()

                student_df = pd.read_sql_query("""
                    SELECT id, register_number
                    FROM students
                """, conn)

                conn.close()

                student_map = dict(
                    zip(
                        student_df["register_number"].astype(str),
                        student_df["id"]
                    )
                )

                success = 0
                failed = 0

                for _, row in excel_df.iterrows():

                    reg_no = str(row["register_number"]).strip()

                    student_id = student_map.get(reg_no)

                    try:
                        mark = float(row["marks_obtained"])

                        if (
                            student_id is None
                            or not 0 <= mark <= max_excel
                        ):
                            failed += 1
                            continue

                        save_marks(
                            int(student_id),
                            assessment_excel,
                            subject_excel,
                            str(date_excel),
                            max_excel,
                            mark,
                            str(row.get("remarks", ""))
                        )

                        success += 1

                    except (ValueError, TypeError):
                        failed += 1

                st.success(f"Imported: {success}")
                st.warning(f"Skipped: {failed}")


# TAB 3 - REPORT
with tab3:

    st.subheader("Student Marks Report")

    conn = get_connection()

    report = pd.read_sql_query("""
        SELECT
            s.register_number,
            s.student_name,
            d.department_name,
            s.batch,
            m.assessment_name,
            m.subject,
            m.maximum_marks,
            m.marks_obtained,
            m.remarks
        FROM marks m
        JOIN students s ON m.student_id=s.id
        LEFT JOIN departments d ON s.department_id=d.id
        ORDER BY s.student_name
    """, conn)

    conn.close()

    if not report.empty:

        st.metric("Total Mark Records", len(report))

        st.dataframe(
            report,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Marks Report",
            report.to_csv(index=False).encode("utf-8"),
            "student_marks_report.csv",
            "text/csv"
        )

    else:

        st.info("No marks records available yet.")
