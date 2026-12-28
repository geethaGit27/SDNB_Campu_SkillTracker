
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

# ==================================================
# CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent
PAGES_DIR = BASE_DIR / "pages"

load_dotenv(BASE_DIR / ".env")

st.set_page_config(
    page_title="Skill Development Tracker",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ==================================================
# CSS LOADING
# Supports styles/style.css OR styles.css
# ==================================================

css_candidates = [
    BASE_DIR / "styles" / "style.css",
    BASE_DIR / "styles.css"
]

for css_file in css_candidates:
    if css_file.exists():
        st.markdown(
            f"<style>{css_file.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True
        )
        break

# ==================================================
# SUPABASE CREDENTIALS
# ==================================================

SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip()
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "").strip()

try:
    cloud_url = st.secrets.get("SUPABASE_URL", "")
    cloud_key = st.secrets.get("SUPABASE_KEY", "")

    if cloud_url:
        SUPABASE_URL = cloud_url.strip()

    if cloud_key:
        SUPABASE_KEY = cloud_key.strip()

except Exception:
    pass

SUPABASE_URL = SUPABASE_URL.rstrip("/")


def get_supabase_client():
    if not SUPABASE_URL or not SUPABASE_KEY:
        return None

    return create_client(SUPABASE_URL, SUPABASE_KEY)


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "logged_in": False,
    "access_token": None,
    "refresh_token": None,
    "user_profile": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# ==================================================
# BRANDING PANEL
# ==================================================

def show_branding():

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
            LEARN &nbsp; • &nbsp; TRACK &nbsp; • &nbsp; GROW
        </div>

    </div>
    """, unsafe_allow_html=True)


# ==================================================
# LOGIN FUNCTION
# ==================================================

def login_user(email, password):

    if not SUPABASE_URL or not SUPABASE_KEY:
        st.error(
            "Supabase credentials are missing. "
            "Please check Streamlit Cloud Secrets."
        )
        return

    try:
        client = get_supabase_client()

        response = client.auth.sign_in_with_password({
            "email": email.strip(),
            "password": password
        })

        user = response.user
        session = response.session

        if not user or not session:
            st.error("Login failed. Please try again.")
            return

        profile_response = (
            client.table("profiles")
            .select(
                "id,email,display_name,role,is_active,department_id"
            )
            .eq("id", user.id)
            .maybe_single()
            .execute()
        )

        profile = profile_response.data

        if not profile:
            st.error(
                "Your authentication is successful, but your "
                "staff profile has not been created. "
                "Please contact the administrator."
            )
            return

        if not profile.get("is_active"):
            st.error(
                "Your account is inactive. "
                "Please contact the administrator."
            )
            return

        role = str(profile.get("role", "")).lower()

        if role not in ["admin", "management", "mentor"]:
            st.error("Your account does not have an authorised role.")
            return

        st.session_state.logged_in = True
        st.session_state.access_token = session.access_token
        st.session_state.refresh_token = session.refresh_token
        st.session_state.user_profile = profile

        st.rerun()

    except Exception as error:
        st.error("Unable to log in. Please check your login details.")
        st.caption(str(error))


# ==================================================
# SIGNUP FUNCTION
# ==================================================

def signup_user(name, email, password, confirm_password):

    if not SUPABASE_URL or not SUPABASE_KEY:
        st.error("Supabase credentials are missing.")
        return

    if not name.strip() or not email.strip():
        st.error("Please enter your name and email.")
        return

    if len(password) < 8:
        st.error("Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        st.error("Passwords do not match.")
        return

    try:
        client = get_supabase_client()

        response = client.auth.sign_up({
            "email": email.strip(),
            "password": password,
            "options": {
                "data": {
                    "display_name": name.strip()
                }
            }
        })

        if response.user:
            st.success(
                "Registration submitted successfully. "
                "Please verify your email if email confirmation "
                "is enabled. Contact the administrator to have "
                "your Staff profile and access approved."
            )

    except Exception as error:
        st.error("Registration could not be completed.")
        st.caption(str(error))


# ==================================================
# HOMEPAGE
# ==================================================

def homepage():

    # Real Streamlit columns, not HTML wrappers.
    left_panel, right_panel = st.columns(
        [1.15, 0.85],
        gap="large",
        vertical_alignment="center"
    )

    with left_panel:
        show_branding()

    with right_panel:

        with st.container(border=True):

            st.markdown("""
            <div class="login-card-heading">
                <h2>Welcome</h2>
                <p>Access your campus skill development portal</p>
            </div>
            """, unsafe_allow_html=True)

            login_tab, signup_tab = st.tabs([
                "LOGIN",
                "SIGN UP"
            ])

            with login_tab:

                with st.form("login_form"):

                    email = st.text_input(
                        "Email Address",
                        placeholder="Enter your registered email"
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password"
                    )

                    submitted = st.form_submit_button(
                        "SIGN IN",
                        use_container_width=True
                    )

                    if submitted:
                        if not email or not password:
                            st.error("Please enter email and password.")
                        else:
                            login_user(email, password)

            with signup_tab:

                with st.form("signup_form"):

                    name = st.text_input(
                        "Full Name",
                        placeholder="Enter your full name"
                    )

                    new_email = st.text_input(
                        "Email Address",
                        placeholder="Enter your email"
                    )

                    new_password = st.text_input(
                        "Create Password",
                        type="password",
                        placeholder="Minimum 8 characters"
                    )

                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="Re-enter your password"
                    )

                    signup_submitted = st.form_submit_button(
                        "CREATE ACCOUNT",
                        use_container_width=True
                    )

                    if signup_submitted:
                        signup_user(
                            name,
                            new_email,
                            new_password,
                            confirm_password
                        )

            st.markdown("""
            <div class="login-note">
                Secure portal access for authorised campus users.
                <br>
                FACEPrep Campus × SDNB Vaishnav College for Women
            </div>
            """, unsafe_allow_html=True)


# ==================================================
# AUTHENTICATED SUPABASE CLIENT
# ==================================================

def get_authenticated_client():

    client = get_supabase_client()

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


# ==================================================
# APPLICATION NAVIGATION
# ==================================================

PAGES = {
    "Dashboard": ("pages/dashboard.py", "📊"),
    "Department Management": (
        "pages/department_management.py", "🏢"
    ),
    "Student Management": (
        "pages/student_management.py", "👩‍🎓"
    ),
    "Skills Management": ("pages/skills.py", "📚"),
    "Mentor Tracking": ("pages/mentor_tracking.py", "👨‍🏫"),
    "Marks Entry": ("pages/marks_entry.py", "📝"),
    "Classroom Observation": (
        "pages/classroom_observation.py", "🏫"
    ),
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

    if role == "admin":
        allowed_pages = list(PAGES.keys())

    elif role in ["management", "mentor"]:
        allowed_pages = [
            "Dashboard",
            "Student Management",
            "Skills Management",
            "Mentor Tracking",
            "Marks Entry",
            "Classroom Observation",
            "Weekly Reports",
        ]

    else:
        st.error("Unauthorised account.")
        st.stop()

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

        if st.button("LOGOUT", use_container_width=True):

            try:
                client = get_authenticated_client()
                if client:
                    client.auth.sign_out()
            except Exception:
                pass

            for key, value in defaults.items():
                st.session_state[key] = value

            st.rerun()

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


# ==================================================
# MAIN
# ==================================================

if st.session_state.logged_in:
    application_page()
else:
    homepage()
