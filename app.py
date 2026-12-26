
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
PAGES_DIR = BASE_DIR / "pages"

load_dotenv(BASE_DIR / ".env")

st.set_page_config(
    page_title="Skill Development Tracker",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# LOAD CSS
# --------------------------------------------------

css_file = BASE_DIR / "styles" / "style.css"

if css_file.exists():
    with open(css_file, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )


# --------------------------------------------------
# SUPABASE SETTINGS
# --------------------------------------------------

from dotenv import load_dotenv

load_dotenv(BASE_DIR / ".env")

SUPABASE_URL = ""
SUPABASE_KEY = ""

# First try Streamlit Cloud Secrets
try:
    SUPABASE_URL = st.secrets["SUPABASE_URL"]
    SUPABASE_KEY = st.secrets["SUPABASE_KEY"]
except Exception:
    pass

# Fall back to local .env
if not SUPABASE_URL:
    SUPABASE_URL = os.getenv("SUPABASE_URL", "")

if not SUPABASE_KEY:
    SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")

SUPABASE_URL = SUPABASE_URL.strip().rstrip("/")
SUPABASE_KEY = SUPABASE_KEY.strip()

# Check credentials without displaying their values
if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Supabase credentials are missing.")
    st.write("URL detected:", bool(SUPABASE_URL))
    st.write("Key detected:", bool(SUPABASE_KEY))



# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if "user_profile" not in st.session_state:
    st.session_state.user_profile = None


# --------------------------------------------------
# LOGIN PAGE
# --------------------------------------------------

def login_page():

    st.markdown('<div class="login-wrapper">', unsafe_allow_html=True)

    left_panel, right_panel = st.columns(
        [1.25, 0.85],
        gap="large",
        vertical_alignment="center"
    )

    # ---------------- LEFT PANEL ----------------

    with left_panel:

        st.markdown("""
        <div class="brand-panel">

            <div class="brand-top">
                FACEPrep Campus
                <span class="brand-cross">×</span>
                SDNB
            </div>

            <div class="brand-line"></div>

            <div class="brand-heading">
                SKILL<br>
                DEVELOPMENT<br>
                TRACKER
            </div>

            <div class="brand-subtitle">
                CAMPUS SKILL DEVELOPMENT<br>
                & MONITORING SYSTEM
            </div>

            <div class="brand-description">
                A centralised platform to monitor student
                skill development, academic progress,
                assessments and mentor activities.
            </div>

            <div class="brand-footer">
                LEARN  •  TRACK  •  GROW
            </div>

        </div>
        """, unsafe_allow_html=True)

    # ---------------- RIGHT PANEL ----------------

    with right_panel:

        st.markdown('<div class="login-card">', unsafe_allow_html=True)

        st.markdown("""
        <div class="login-card-heading">
            <h2>Welcome Back</h2>
            <p>Sign in to access your dashboard</p>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form", clear_on_submit=False):

            email = st.text_input(
                "Email Address",
                placeholder="Enter your registered email"
            )

            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter your password"
            )

            login_button = st.form_submit_button(
                "LOGIN",
                use_container_width=True
            )

            if login_button:

                if not email or not password:
                    st.error("Please enter your email and password.")

                elif not SUPABASE_URL or not SUPABASE_KEY:
                    st.error(
                        "Supabase credentials are missing. "
                        "Check your .env file or Streamlit Secrets."
                    )

                else:
                    try:
                        client = create_supabase_client()

                        response = client.auth.sign_in_with_password({
                            "email": email.strip(),
                            "password": password
                        })

                        user = response.user
                        session = response.session

                        if not user or not session:
                            st.error("Login failed. Please try again.")

                        else:
                            profile_response = (
                                client.table("profiles")
                                .select(
                                    "id,email,display_name,role,"
                                    "is_active,department_id"
                                )
                                .eq("id", user.id)
                                .maybe_single()
                                .execute()
                            )

                            profile = profile_response.data

                            if not profile:
                                st.error(
                                    "Your profile was not found. "
                                    "Please contact the administrator."
                                )

                            elif not profile.get("is_active"):
                                st.error(
                                    "Your account is inactive. "
                                    "Please contact the administrator."
                                )

                            else:
                                st.session_state.logged_in = True
                                st.session_state.access_token = (
                                    session.access_token
                                )
                                st.session_state.refresh_token = (
                                    session.refresh_token
                                )
                                st.session_state.user_profile = profile

                                st.rerun()

                    except Exception as error:
                        st.error(
                            "Unable to log in. Check your credentials "
                            "or contact the administrator."
                        )
                        st.caption(str(error))

        st.markdown("""
        <div class="login-note">
            Secure access for authorised Admin and Staff users.
        </div>
        """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


# --------------------------------------------------
# AUTHENTICATED CLIENT
# --------------------------------------------------

def get_authenticated_client():

    client = create_supabase_client()

    if client is None:
        return None

    if (
        st.session_state.access_token
        and st.session_state.refresh_token
    ):
        client.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )

    return client


# --------------------------------------------------
# APPLICATION PAGES
# --------------------------------------------------

PAGES = {
    "Dashboard": ("pages/dashboard.py", "📊"),
    "Department Management": ("pages/department_management.py", "🏢"),
    "Student Management": ("pages/student_management.py", "👩‍🎓"),
    "Skills Management": ("pages/skills.py", "📚"),
    "Mentor Tracking": ("pages/mentor_tracking.py", "👨‍🏫"),
    "Marks Entry": ("pages/marks_entry.py", "📝"),
    "Classroom Observation": ("pages/classroom_observation.py", "🏫"),
    "Weekly Reports": ("pages/weekly_reports.py", "📅"),
    "Excel Import": ("pages/excel_import.py", "📥"),
}


def application_page():

    profile = st.session_state.user_profile

    if not profile:
        st.session_state.logged_in = False
        st.rerun()

    role = str(profile.get("role", "")).lower()

    display_name = (
        profile.get("display_name")
        or profile.get("email")
        or "User"
    )

    if role not in ["admin", "management", "mentor"]:
        st.error("Your account does not have an authorised role.")
        st.stop()

    # Admin gets all pages.
    # Management and Mentor get staff pages.
    if role == "admin":
        allowed_pages = list(PAGES.keys())

    else:
        allowed_pages = [
            "Dashboard",
            "Student Management",
            "Skills Management",
            "Mentor Tracking",
            "Marks Entry",
            "Classroom Observation",
            "Weekly Reports",
        ]

    # ---------------- SIDEBAR ----------------

    with st.sidebar:

        st.markdown("""
        <div class="sidebar-brand">
            <h2>SkillTrack</h2>
            <p>Campus Monitoring System</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        st.markdown(
            f"""
            <div class="user-profile">
                <div class="user-name">{display_name}</div>
                <div class="user-role">{role.upper()}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("---")

        if st.button("Logout", use_container_width=True):
            try:
                client = get_authenticated_client()
                if client:
                    client.auth.sign_out()
            except Exception:
                pass

            st.session_state.logged_in = False
            st.session_state.access_token = None
            st.session_state.refresh_token = None
            st.session_state.user_profile = None

            st.rerun()

    # ---------------- NAVIGATION ----------------

    navigation_pages = []

    for page_name in allowed_pages:

        page_path, page_icon = PAGES[page_name]

        if not (BASE_DIR / page_path).exists():
            st.error(f"Page file not found: {page_path}")
            st.stop()

        navigation_pages.append(
            st.Page(
                page_path,
                title=page_name,
                icon=page_icon
            )
        )

    selected_page = st.navigation(navigation_pages)
    selected_page.run()


# --------------------------------------------------
# MAIN APPLICATION
# --------------------------------------------------

if st.session_state.logged_in:

    try:
        authenticated_client = get_authenticated_client()

        if authenticated_client is None:
            st.error("Supabase credentials are missing.")
            st.stop()

        application_page()

    except Exception as error:
        st.error("Your session has expired. Please log in again.")
        st.caption(str(error))

        st.session_state.logged_in = False
        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.session_state.user_profile = None

        st.rerun()

else:
    login_page()
