
import streamlit as st

st.set_page_config(
    page_title="Campus SkillTrack Dashboard",
    page_icon="🎓",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #f5f7fb;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1450px;
}

.dashboard-header {
    background: linear-gradient(120deg, #101f3d, #233f69);
    padding: 35px;
    border-radius: 16px;
    color: white;
    margin-bottom: 25px;
}

.dashboard-header h1 {
    color: white;
    font-size: 32px;
    font-weight: 700;
    margin-bottom: 8px;
}

.dashboard-header p {
    color: #dbe5f5;
    font-size: 15px;
}

.section-heading {
    color: #172b4d;
    font-size: 21px;
    font-weight: 700;
    margin-top: 25px;
    margin-bottom: 15px;
}

.metric-card {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 12px;
    padding: 20px;
    min-height: 115px;
    box-shadow: 0 3px 12px rgba(20, 40, 70, 0.04);
}

.metric-label {
    color: #68778d;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    color: #172b4d;
    font-size: 29px;
    font-weight: 700;
    margin-top: 8px;
}

.department-card {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 10px;
    padding: 17px;
    min-height: 90px;
    margin-bottom: 12px;
}

.department-name {
    color: #243957;
    font-size: 14px;
    font-weight: 650;
}

.module-card {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 12px;
    padding: 18px;
    min-height: 125px;
    margin-bottom: 12px;
}

.module-title {
    color: #172b4d;
    font-size: 16px;
    font-weight: 700;
    margin-bottom: 7px;
}

.module-description {
    color: #718096;
    font-size: 13px;
}

.footer-text {
    color: #8994a5;
    text-align: center;
    font-size: 12px;
    padding-top: 30px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DASHBOARD HEADER
# --------------------------------------------------

st.markdown("""
<div class="dashboard-header">

    <div style="font-size:14px; letter-spacing:2px;">
        FACEPrep Campus × SDNB Vaishnav College for Women
    </div>

    <h1>Campus SkillTrack</h1>

    <p>
        Centralised Skill Development Monitoring & Management System
    </p>

    <div style="margin-top:20px; font-size:13px; color:#f2d58a;">
        LEARN &nbsp; • &nbsp; TRACK &nbsp; • &nbsp; GROW
    </div>

</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# WELCOME MESSAGE
# --------------------------------------------------

profile = st.session_state.get("profile", {})

if not isinstance(profile, dict):
    profile = {}

display_name = (
    profile.get("display_name")
    or profile.get("email")
    or "Campus Team"
)

st.markdown(f"""
<div style="margin-bottom:22px;">
    <div style="font-size:23px; font-weight:700; color:#172b4d;">
        Welcome, {display_name}!
    </div>
    <div style="color:#718096; font-size:14px;">
        Monitor academic skill development activities across all departments.
    </div>
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SUMMARY METRICS
# --------------------------------------------------

st.markdown('<div class="section-heading">Campus Overview</div>',
            unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

metrics = [
    (col1, "Departments", "08"),
    (col2, "Academic Batches", "03"),
    (col3, "Skill Trackers", "32+"),
    (col4, "Monitoring", "Weekly")
]

for col, label, value in metrics:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """, unsafe_allow_html=True)


# --------------------------------------------------
# DEPARTMENT SECTION
# --------------------------------------------------

st.markdown('<div class="section-heading">Academic Departments</div>',
            unsafe_allow_html=True)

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

department_columns = st.columns(4)

for index, department in enumerate(departments):
    with department_columns[index % 4]:
        st.markdown(f"""
        <div class="department-card">
            <div class="department-name">
                {department}
            </div>
        </div>
        """, unsafe_allow_html=True)


# --------------------------------------------------
# MANAGEMENT MODULES
# --------------------------------------------------

st.markdown('<div class="section-heading">Campus Management</div>',
            unsafe_allow_html=True)

modules = [
    ("👩‍🎓 Student Management",
     "Manage student profiles, departments, batches and shifts.",
     "Student Management"),

    ("💻 Skill Management",
     "Create skills, schedule sessions and manage skill trackers.",
     "Skill Management"),

    ("👩‍🏫 Mentor Tracking",
     "Monitor mentor activities and weekly skill development progress.",
     "Mentor Tracking"),

    ("📊 Marks Entry",
     "Enter, upload and review student assessment marks.",
     "Marks Entry"),

    ("📋 Classroom Observation",
     "Record classroom observations and staff feedback.",
     "Classroom Observation"),

    ("📈 Weekly Reports",
     "Review planned, completed and pending activities.",
     "Weekly Reports"),

    ("🏢 Department Management",
     "Manage departments and academic information.",
     "Department Management"),

    ("📥 Excel Import",
     "Import student details and assessment data using Excel.",
     "Excel Import")
]

module_columns = st.columns(4)

for index, (title, description, page_name) in enumerate(modules):
    with module_columns[index % 4]:
        st.markdown(f"""
        <div class="module-card">
            <div class="module-title">{title}</div>
            <div class="module-description">{description}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.button(
            "Open Module",
            key=f"module_{index}",
            use_container_width=True
        ):
            st.session_state["selected_page"] = page_name
            st.rerun()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<div class="footer-text">
    FACEPrep Campus | SDNB Vaishnav College for Women |
    Campus SkillTrack © 2026
</div>
""", unsafe_allow_html=True)
