import os
import streamlit as st

from dotenv import load_dotenv
from pathlib import Path
from supabase import create_client

load_dotenv()


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Skill Development Tracker",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
PAGES_DIR = BASE_DIR / "pages"
CSS_PATH = BASE_DIR / "styles" / "style.css"

# ==================================================
# LOAD CSS
# ==================================================

if CSS_PATH.exists():
    css = CSS_PATH.read_text(encoding="utf-8")
    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )

# ==================================================
# SUPABASE CONFIGURATION
# ==================================================

SUPABASE_URL = st.secrets.get(
    "SUPABASE_URL",
    os.getenv("SUPABASE_URL", "")
)

SUPABASE_KEY = st.secrets.get(
    "SUPABASE_KEY",
    os.getenv("SUPABASE_KEY", "")
)


def get_auth_client():

    if not SUPABASE_URL or not SUPABASE_KEY:
        st.error("Supabase credentials are missing.")
        st.stop()

    return create_client(SUPABASE_URL, SUPABASE_KEY)


# ==================================================
# SESSION STATE
# ==================================================

defaults = {
    "logged_in": False,
    "access_token": None,
    "refresh_token": None,
    "user_profile": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def clear_login():

    st.session_state.logged_in = False
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.user_profile = None


# ==================================================
# ROLE DISPLAY
# ==================================================

def get_display_role(role):

    role = str(role).lower()

    if role == "admin":
        return "Admin"

    if role in ("management", "mentor"):
        return "Staff"

    return "Unknown"


# ==================================================
# LOGIN PAGE
# ==================================================

def login_page():

    st.markdown(
        """
        <div class="login-brand">
            <div class="login-icon">🎓</div>

            <h1>SKILL DEVELOPMENT TRACKER</h1>

            <p class="login-subtitle">
                CAMPUS SKILL DEVELOPMENT & MONITORING SYSTEM
            </p>

            <div class="login-divider"></div>

            <p class="college-name">
                FACEPrep Campus<br>
                SDNB Vaishnav College for Women
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    _, center, _ = st.columns([1, 1.15, 1])

    with center:

        st.markdown(
            """
            <div class="login-heading">
                <h2>Welcome Back!</h2>
                <p>Sign in to continue to your workspace.</p>
            </div>
            """,
            unsafe_allow_html=True
        )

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
                "LOGIN",
                use_container_width=True
            )

        if submitted:

            if not email.strip() or not password:
                st.warning("Please enter your email and password.")

            else:
                try:

                    client = get_auth_client()

                    response = client.auth.sign_in_with_password({
                        "email": email.strip(),
                        "password": password
                    })

                    if not response.session:
                        st.error("Unable to sign in. Please try again.")
                        return

                    user = response.user
                    session = response.session

                    # Store authenticated session
                    st.session_state.access_token = (
                        session.access_token
                    )

                    st.session_state.refresh_token = (
                        session.refresh_token
                    )

                    # Retrieve the user's profile
                    profile_response = (
                        client.table("profiles")
                        .select(
                            "id,email,display_name,role,"
                            "is_active,department_id"
                        )
                        .eq("id", str(user.id))
                        .limit(1)
                        .execute()
                    )

                    profiles = profile_response.data

                    if not profiles:
                        client.auth.sign_out()
                        clear_login()

                        st.error(
                            "Your profile was not found. "
                            "Please contact the administrator."
                        )
                        return

                    profile = profiles[0]

                    if not profile.get("is_active"):
                        client.auth.sign_out()
                        clear_login()

                        st.error(
                            "Your account is inactive. "
                            "Please contact the administrator."
                        )
                        return

                    role = str(
                        profile.get("role", "")
                    ).strip().lower()

                    if role not in ("admin", "management", "mentor"):
                        client.auth.sign_out()
                        clear_login()

                        st.error("Your account has an invalid role.")
                        return

                    st.session_state.user_profile = profile
                    st.session_state.logged_in = True

                    st.rerun()

                except Exception as error:
                    clear_login()

                    st.error(
                        "Login failed. Please check your credentials "
                        "or contact the administrator."
                    )

    st.markdown(
        """
        <div class="login-footer">
            Authorized access only · Admin and Staff
        </div>
        """,
        unsafe_allow_html=True
    )


# ==================================================
# AUTHENTICATION CHECK
# ==================================================

if st.session_state.logged_in:

    try:

        auth_client = get_auth_client()

        auth_client.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )

        auth_user = auth_client.auth.get_user()

        if not auth_user.user:
            raise Exception("Session expired")

    except Exception:
        clear_login()
        st.rerun()


# ==================================================
# DISPLAY LOGIN FIRST
# ==================================================

if not st.session_state.logged_in:
    login_page()
    st.stop()


# ==================================================
# LOGGED-IN USER DETAILS
# ==================================================

profile = st.session_state.user_profile

user_name = (
    profile.get("display_name")
    or profile.get("email")
    or "User"
)

user_role = str(profile.get("role", "")).lower()
display_role = get_display_role(user_role)


# ==================================================
# SIDEBAR BRANDING
# ==================================================

st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <div class="sidebar-logo">🎓</div>
        <h2>SKILL DEVELOPMENT TRACKER</h2>
        <p>FACEPrep Campus</p>
        <p>SDNB Vaishnav College for Women</p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

st.sidebar.markdown(
    f"""
    <div class="user-card">
        <div class="user-name">{user_name}</div>
        <div class="user-role">{display_role}</div>
    </div>
    """,
    unsafe_allow_html=True
)

if st.sidebar.button(
    "Logout",
    use_container_width=True,
    key="logout_button"
):

    try:
        auth_client.auth.sign_out()
    except Exception:
        pass

    clear_login()
    st.rerun()

st.sidebar.divider()


# ==================================================
# PAGE DEFINITIONS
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
# ROLE-BASED NAVIGATION
# ==================================================

ADMIN_PAGES = list(PAGES.keys())

STAFF_PAGES = [
    "dashboard",
    "student_management",
    "skills",
    "mentor_tracking",
    "marks_entry",
    "classroom_observation",
    "weekly_reports"
]

if user_role == "admin":
    allowed_pages = ADMIN_PAGES
else:
    # Management and mentors are displayed as Staff.
    allowed_pages = STAFF_PAGES


# ==================================================
# CREATE NAVIGATION
# ==================================================

navigation_pages = []
missing_pages = []

for page_key in allowed_pages:

    page_info = PAGES[page_key]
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


if not navigation_pages:
    st.error("No application pages were found.")
    st.stop()


if missing_pages:
    st.sidebar.warning(
        "Missing pages: " + ", ".join(missing_pages)
    )


# ==================================================
# SIDEBAR FOOTER
# ==================================================

st.sidebar.divider()

st.sidebar.caption(
    "Campus Skill Development & Placement Monitoring"
)

st.sidebar.caption("© 2026 FACEPrep Campus")


# ==================================================
# APPLICATION NAVIGATION
# ==================================================

pg = st.navigation(
    navigation_pages,
    position="sidebar"
)

pg.run()
