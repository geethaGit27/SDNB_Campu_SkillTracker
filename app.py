import streamlit as st
import os
from pathlib import Path
from dotenv import load_dotenv


from database import supabase
--------------------------------------------------
PAGE CONFIGURATION
--------------------------------------------------
st.set_page_config(
page_title="CampusSkill Tracker",
page_icon="🎓",
layout="wide",
initial_sidebar_state="expanded"
)
from pathlib import Path

css_path = Path(__file__).parent / "styles" / "style.css"

if css_path.exists():
    st.markdown(
        f"<style>{css_path.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True
    )
--------------------------------------------------
CUSTOM CSS
--------------------------------------------------
st.markdown("""

<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: #f5f7fb;
    }

    [data-testid="stSidebar"] {
        background: #111827;
    }

    [data-testid="stSidebar"] * {
        color: #ffffff;
    }

    .brand-title {
        font-size: 38px;
        font-weight: 800;
        color: #172554;
        line-height: 1.2;
        margin-bottom: 10px;
    }

    .brand-subtitle {
        font-size: 17px;
        color: #475569;
        line-height: 1.7;
    }

    .brand-tag {
        color: #2563eb;
        font-size: 13px;
        font-weight: 700;
        letter-spacing: 2px;
    }

    .login-card {
        background: white;
        padding: 30px;
        border-radius: 18px;
        border: 1px solid #e5e7eb;
        box-shadow: 0 12px 35px rgba(15, 23, 42, 0.07);
    }

    .login-heading {
        font-size: 26px;
        font-weight: 750;
        color: #172554;
        margin-bottom: 5px;
    }

    .login-caption {
        color: #64748b;
        font-size: 14px;
        margin-bottom: 22px;
    }

    .stButton > button {
        border-radius: 9px;
        font-weight: 600;
        min-height: 42px;
    }

    div[data-testid="stForm"] {
        background: white;
        padding: 20px;
        border: 1px solid #e5e7eb;
        border-radius: 12px;
    }

    .section-heading {
        color: #172554;
        font-weight: 700;
    }

    #MainMenu {
        visibility: hidden;
    }

    footer {
        visibility: hidden;
    }
</style>


""", unsafe_allow_html=True)
--------------------------------------------------
ENVIRONMENT
--------------------------------------------------
load_dotenv(Path(file).resolve().parent / ".env")
--------------------------------------------------
PAGE CONFIGURATION AND ACCESS
--------------------------------------------------
PAGES = {
"Dashboard": ("pages/dashboard.py", "🏠"),

"Department Management": (
"pages/department_management.py", "🏢"
),

"Student Management": (
"pages/student_management.py", "👨‍🎓"
),

"Skills Management": (
"pages/skills.py", "📚"
),

"Mentor Tracking": (
"pages/mentor_tracking.py", "👩‍🏫"
),

"Marks Entry": (
"pages/marks_entry.py", "📝"
),

"Classroom Observation": (
"pages/classroom_observation.py", "👀"
),

"Weekly Reports": (
"pages/weekly_reports.py", "📊"
),

"Excel Import": (
"pages/excel_import.py", "📂"
),

"Faculty Approval": (
"pages/faculty_approval.py", "👩‍🏫"
),
}

ROLE_PAGES = {
"admin": list(PAGES.keys()),

"management": [
"Dashboard",
"Student Management",
"Skills Management",
"Mentor Tracking",
"Marks Entry",
"Classroom Observation",
"Weekly Reports",
],

"mentor": [
"Dashboard",
"Student Management",
"Skills Management",
"Mentor Tracking",
"Marks Entry",
"Classroom Observation",
"Weekly Reports",
],
}
--------------------------------------------------
SESSION STATE
--------------------------------------------------
if "user_profile" not in st.session_state:
st.session_state.user_profile = None

if "login_mode" not in st.session_state:
st.session_state.login_mode = "Faculty"
--------------------------------------------------
AUTHENTICATION HELPERS
--------------------------------------------------
def clear_login_session():
try:
supabase.auth.sign_out()
except Exception:
pass

st.session_state.user_profile = None
st.session_state.login_mode = "Faculty"

def get_profile(user_id):
response = (
supabase.table("profiles")
.select("*")
.eq("id", user_id)
.limit(1)
.execute()
)

if response.data:
return response.data[0]

return None

def login_user(email, password, selected_role):
try:
response = supabase.auth.sign_in_with_password({
"email": email,
"password": password
})

if not response.user:
st.error("Login failed. Please check your credentials.")
return

profile = get_profile(response.user.id)

if not profile:
st.error(
"Your profile has not been created. "
"Please contact the administrator."
)
return

if not profile.get("is_active", False):
st.warning(
"Your account is awaiting Admin approval. "
"Please contact the administrator."
)
return

actual_role = profile.get("role", "").lower()

if selected_role == "Admin" and actual_role != "admin":
st.error("This account does not have Admin access.")
clear_login_session()
return

if selected_role == "Faculty" and actual_role not in [
"management", "mentor"
]:
st.error("This account does not have Faculty access.")
clear_login_session()
return

st.session_state.user_profile = profile
st.success("Login successful!")
st.rerun()

except Exception as error:
st.error(f"Login error: {error}")

def signup_user(name, email, password):
try:
response = supabase.auth.sign_up({
"email": email,
"password": password,
"options": {
"data": {
"display_name": name,
"requested_role": "faculty"
}
}
})

if response.user:
st.success(
"Registration submitted successfully. "
"Your account will be available after Admin approval."
)
st.info(
"If email confirmation is enabled in Supabase, "
"please verify your email first."
)
else:
st.error("Registration could not be completed.")

except Exception as error:
st.error(f"Signup error: {error}")
--------------------------------------------------
LOGIN / SIGNUP HOME PAGE
--------------------------------------------------
def home_page():

left, right = st.columns([1.15, 0.85], gap="large")

with left:
st.write("")
st.write("")
st.markdown(
'<div class="brand-tag">FACEPREP CAMPUS × SDNB VAISHNAV COLLEGE</div>',
unsafe_allow_html=True
)

st.markdown(
'<div class="brand-title">CampusSkill<br>Tracker</div>',
unsafe_allow_html=True
)

st.markdown(
"""
<div class="brand-subtitle">
Centralised Skill Development<br>
Monitoring & Management System
</div>
""",
unsafe_allow_html=True
)

st.write("")
st.write("")

st.markdown("### One platform. Every department.")
st.markdown("""
- Track student skill development.
- Monitor faculty and department activities.
- Manage marks, assessments and reports.
- Monitor progress through centralised dashboards.
""")

st.write("")
st.caption("Empowering students through structured skill development.")

with right:
st.write("")
st.write("")

st.markdown('<div class="login-card">', unsafe_allow_html=True)

st.markdown(
'<div class="login-heading">Welcome Back</div>',
unsafe_allow_html=True
)

st.markdown(
'<div class="login-caption">Sign in to continue to your workspace.</div>',
unsafe_allow_html=True
)

login_tab, signup_tab = st.tabs(["LOGIN", "FACULTY SIGN UP"])

# ---------------- LOGIN ----------------

with login_tab:

selected_role = st.radio(
"Select Login Type",
["Admin", "Faculty"],
horizontal=True,
key="login_role"
)

email = st.text_input(
"Email Address",
placeholder="Enter your registered email",
key="login_email"
)

password = st.text_input(
"Password",
type="password",
placeholder="Enter your password",
key="login_password"
)

if st.button(
f"Login as {selected_role}",
use_container_width=True,
type="primary"
):
if not email or not password:
st.warning("Please enter your email and password.")
else:
login_user(email, password, selected_role)

# ---------------- SIGN UP ----------------

with signup_tab:

st.markdown("### Faculty Registration")

st.caption(
"Register your faculty account. "
"Admin approval is required before login."
)

faculty_name = st.text_input(
"Full Name",
placeholder="Enter your full name",
key="signup_name"
)

faculty_email = st.text_input(
"Email Address",
placeholder="Enter your email",
key="signup_email"
)

faculty_password = st.text_input(
"Create Password",
type="password",
placeholder="Minimum 6 characters",
key="signup_password"
)

confirm_password = st.text_input(
"Confirm Password",
type="password",
key="signup_confirm"
)

if st.button(
"Submit Registration",
use_container_width=True,
type="primary"
):
if not faculty_name or not faculty_email:
st.warning("Please complete all fields.")

elif len(faculty_password) < 6:
st.warning("Password must contain at least 6 characters.")

elif faculty_password != confirm_password:
st.error("Passwords do not match.")

else:
signup_user(
faculty_name,
faculty_email,
faculty_password
)

st.markdown('</div>', unsafe_allow_html=True)
--------------------------------------------------
AUTHENTICATED APPLICATION
--------------------------------------------------
def application_page():

profile = st.session_state.user_profile

role = profile.get("role", "").lower()

if role not in ROLE_PAGES:
st.error("Your account does not have an authorised role.")
if st.button("Logout"):
clear_login_session()
st.rerun()
st.stop()

allowed_pages = ROLE_PAGES[role]

navigation_pages = []

for page_name in allowed_pages:

if page_name not in PAGES:
continue

page_path, page_icon = PAGES[page_name]

if not Path(page_path).exists():
st.warning(f"Page file not found: {page_path}")
continue

navigation_pages.append(
st.Page(
page_path,
title=page_name,
icon=page_icon
)
)

if not navigation_pages:
st.error("No pages are available for your account.")
st.stop()

# Register navigation before using page links.
selected_page = st.navigation(
navigation_pages,
position="sidebar"
)

# ---------------- SIDEBAR ----------------

with st.sidebar:

st.markdown("## 🎓 CampusSkill")
st.caption("Skill Development Management")

st.divider()

st.markdown("### User Profile")

st.write(
f"{profile.get('display_name') or 'User'}"
)

st.caption(profile.get("email", ""))

st.info(f"Role: {role.upper()}")

st.divider()

if "Dashboard" in allowed_pages:
st.page_link(
"pages/dashboard.py",
label="Back to Dashboard",
icon="🏠"
)

st.divider()

if st.button(
"Logout",
use_container_width=True,
type="secondary"
):
clear_login_session()
st.rerun()

st.caption("CampusSkill Tracker | FACEPrep Campus")

# ---------------- PAGE CONTENT ----------------

selected_page.run()
--------------------------------------------------
MAIN APPLICATION ROUTER
--------------------------------------------------
if st.session_state.user_profile is None:

# The login screen is the only available page
# until a user successfully signs in.
selected_page = st.navigation(
[
st.Page(
home_page,
title="Welcome",
icon="🎓",
url_path="home"
)
],
position="hidden"
)

selected_page.run()

else:
application_page()