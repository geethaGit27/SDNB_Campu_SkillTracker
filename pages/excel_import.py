
import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(
    page_title="Excel Import",
    page_icon="📥",
    layout="wide"
)

st.title("📥 Excel Import Centre")
st.caption("Upload and validate student and marks data.")

# Download templates

st.subheader("1. Download Excel Templates")

student_template = pd.DataFrame(columns=[
    "Register Number",
    "Student Name",
    "Student ID",
    "Department",
    "Academic Year",
    "Batch",
    "Section"
])

marks_template = pd.DataFrame(columns=[
    "Register Number",
    "Student Name",
    "Assessment Name",
    "Subject",
    "Assessment Date",
    "Maximum Marks",
    "Marks Obtained",
    "Remarks"
])


def excel_download(df, filename):
    buffer = BytesIO()

    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Template")

    st.download_button(
        label=f"Download {filename}",
        data=buffer.getvalue(),
        file_name=filename,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )


col1, col2 = st.columns(2)

with col1:
    excel_download(student_template, "Student_Import_Template.xlsx")

with col2:
    excel_download(marks_template, "Marks_Import_Template.xlsx")

st.divider()

# Upload and validation

st.subheader("2. Upload Excel File")

upload_type = st.selectbox(
    "Select Import Type",
    ["Student Data", "Marks Data"]
)

uploaded_file = st.file_uploader(
    "Choose Excel File",
    type=["xlsx"]
)

if uploaded_file:

    try:
        df = pd.read_excel(uploaded_file)

        st.subheader("3. Preview Uploaded Data")
        st.dataframe(df, use_container_width=True)

        required_columns = (
            student_template.columns.tolist()
            if upload_type == "Student Data"
            else marks_template.columns.tolist()
        )

        missing_columns = [
            col for col in required_columns
            if col not in df.columns
        ]

        if missing_columns:
            st.error(
                "Missing required columns: " + ", ".join(missing_columns)
            )

        elif df.empty:
            st.warning("The uploaded Excel file has no records.")

        else:
            st.success("Excel structure validated.")

            if upload_type == "Student Data":
                invalid_rows = df[
                    df["Register Number"].isna()
                    | df["Student Name"].isna()
                    | df["Department"].isna()
                ]
            else:
                marks = pd.to_numeric(
                    df["Marks Obtained"], errors="coerce"
                )
                maximum = pd.to_numeric(
                    df["Maximum Marks"], errors="coerce"
                )

                invalid_rows = df[
                    df["Register Number"].isna()
                    | df["Assessment Name"].isna()
                    | marks.isna()
                    | maximum.isna()
                    | (marks < 0)
                    | (maximum <= 0)
                    | (marks > maximum)
                ]

            if not invalid_rows.empty:
                st.error(
                    f"{len(invalid_rows)} invalid row(s) found."
                )
                st.dataframe(
                    invalid_rows,
                    use_container_width=True
                )
            else:
                st.success(
                    f"All {len(df)} rows passed basic validation."
                )

                st.info(
                    "This page currently validates and previews data. "
                    "It does not yet insert records into the database."
                )

    except Exception as e:
        st.error(f"Unable to read the Excel file: {e}")
