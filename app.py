
import streamlit as st
from pathlib import Path

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Campus SkillTrack",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)
# ==========================================
# LOAD EXTERNAL CSS
# ==========================================

from pathlib import Path

CSS_PATH = Path(__file__).resolve().parent / "styles" / "style.css"

if CSS_PATH.exists():
    css = CSS_PATH.read_text(encoding="utf-8")
    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )
else:
    st.error(f"CSS file not found: {CSS_PATH}")

# ==================================================
# PROJECT PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
PAGES_DIR = BASE_DIR / "pages"

# ==================================================
# SIDEBAR BRANDING
# ==================================================

st.sidebar.markdown("""
<div style="padding: 12px 5px 15px 5px;">
    <h2 style="
        font-size: 21px;
        font-weight: 700;
        margin: 0;
        line-height: 1.4;
    ">
        🎓 Campus SkillTrack
    </h2>
    <p style="
        font-size: 12px;
        color: #9CA3AF;
        margin-top: 7px;
        line-height: 1.5;
    ">
        FACEPrep Campus<br>
        SDNB Vaishnav College
    </p>
</div>
""", unsafe_allow_html=True)

st.sidebar.divider()

# ==================================================
# NAVIGATION PAGES
# ==================================================

PAGES = {
    "dashboard": {
        "title": "Dashboard",
        "icon": "🏠",
        "file": "dashboard.py"
    },

    "department_management": {
        "title": "Department Management",
        "icon": "🏢",
        "file": "department_management.py"
    },

    "student_management": {
        "title": "Student Management",
        "icon": "🎓",
        "file": "student_management.py"
    },

    "skills": {
        "title": "Skill Management",
        "icon": "📚",
        "file": "skills.py"
    },

    "mentor_tracking": {
        "title": "Mentor Tracking",
        "icon": "👩‍🏫",
        "file": "mentor_tracking.py"
    },

    "marks_entry": {
        "title": "Marks Entry",
        "icon": "📝",
        "file": "marks_entry.py"
    },

    "classroom_observation": {
        "title": "Classroom Observation",
        "icon": "👀",
        "file": "classroom_observation.py"
    },

    "weekly_reports": {
        "title": "Weekly Reports",
        "icon": "📊",
        "file": "weekly_reports.py"
    },

    "excel_import": {
        "title": "Excel Import",
        "icon": "📥",
        "file": "excel_import.py"
    }
}

# ==================================================
# CREATE NAVIGATION
# ==================================================

navigation_pages = []
missing_pages = []

for page_key, page_info in PAGES.items():

    page_path = PAGES_DIR / page_info["file"]

    if page_path.is_file():

        navigation_pages.append(
            st.Page(
                str(page_path),
                title=page_info["title"],
                icon=page_info["icon"],
                default=(page_key == "dashboard")
            )
        )

    else:
        missing_pages.append(page_info["file"])

# ==================================================
# VALIDATE PAGES
# ==================================================

if not navigation_pages:
    st.error("No page files found. Please check your pages folder.")
    st.stop()

if missing_pages:
    st.sidebar.warning(
        "Some page files are missing:\n\n" +
        "\n".join(missing_pages)
    )

# ==================================================
# SIDEBAR FOOTER
# ==================================================

st.sidebar.divider()

st.sidebar.caption("Skill Development & Placement Monitoring")
st.sidebar.caption("© 2026 FACEPrep Campus")

# ==================================================
# RUN NAVIGATION
# ==================================================

pg = st.navigation(
    navigation_pages,
    position="sidebar"
)

pg.run()
