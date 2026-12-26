
import streamlit as st
import os

from pathlib import Path
from supabase import create_client, Client

# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Campus SkillTrack",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
PAGES_DIR = BASE_DIR / "pages"

# ==================================================
# LOAD CSS
# ==================================================

CSS_PATH = BASE_DIR / "styles" / "style.css"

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

    return create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )


# ==================================================
# SESSION STATE
# ==================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "refresh_token" not in st.session_state:
    st.session_state.refresh_token = None

if "user_profile" not in st.session_state:
    st.session_state.user_profile = None


# ==================================================
# LOGIN PAGE
# ==================================================

def login_page():

    st.markdown(
        """
        <div style="text-align:center; padding:35px 10px 15px;">
            <h1 style="color:#1F4E79;">
                🎓 Campus SkillTrack
            </h1>
            <p style="color:#64748B;">
                FACEPrep Campus<br>
                SDNB Vaishnav College for Women
            </p>
            <h3>Welcome Back</h3>
            <p>Sign in to access your campus dashboard.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    _, center, _ = st.columns([1, 1.3, 1])

    with center:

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
                "Sign In",
                use_container_width=True
            )

        if submitted:

            if not email or not password:
                st.warning("Please enter email and password.")
                return

            try:

                client = get_auth_client()

                # Authenticate user
                response = client.auth.sign_in_with_password({
                    "email": email.strip(),
                    "password": password
                })

                if not response.session:
                    st.error("Login failed. Please try again.")
                    return

                user = response.user

                # Store tokens in this Streamlit session
                st.session_state.access_token = (
                    response.session.access_token
                )

                st.session_state.refresh_token = (
                    response.session.refresh_token
                )

                # Retrieve user profile
                profile_response = (
                    client.table("profiles")
                    .select(
                        "id,email,display_name,role,is_active"
                    )
                    .eq("id", str(user.id))
                    .limit(1)
                    .execute()
                )

                profiles = profile_response.data

                if not profiles:
                    client.auth.sign_out()
                    st.session_state.access_token = None
                    st.session_state.refresh_token = None
                    st.error(
                        "Your profile is not registered. "
                        "Please contact the administrator."
                    )
                    return

                profile = profiles[0]

                if not profile.get("is_active"):
                    client.auth.sign_out()
                    st.session_state.access_token = None
                    st.session_state.refresh_token = None
                    st.error("Your account is inactive.")
                    return

                role = str(profile.get("role", "")).lower()

                if role not in ["admin", "management", "mentor"]:
                    client.auth.sign_out()
                    st.session_state.access_token = None
                    st.session_state.refresh_token = None
                    st.error("Your account has an invalid role.")
                    return

                st.session_state.user_profile = profile
                st.session_state.logged_in = True

                st.rerun()

            except Exception:
                st.error(
                    "Login failed. Check your email and password, "
                    "or contact the administrator."
                )


# ==================================================
# RESTORE AUTHENTICATED SESSION
# ==================================================

if st.session_state.logged_in:

    try:

        auth_client = get_auth_client()

        auth_client.auth.set_session(
            st.session_state.access_token,
            st.session_state.refresh_token
        )

        # Verify the session is still valid
        auth_user = auth_client.auth.get_user()

        if not auth_user.user:
            raise Exception("Session expired")

    except Exception:

        st.session_state.logged_in = False
        st.session_state.access_token = None
        st.session_state.refresh_token = None
        st.session_state.user_profile = None

        st.rerun()


# ==================================================
# SHOW LOGIN IF NOT AUTHENTICATED
# ==================================================

if not st.session_state.logged_in:

    login_page()
    st.stop()


# ==================================================
# USER PROFILE
# ==================================================

profile = st.session_state.user_profile

user_name = profile.get("display_name") or profile.get("email")
user_role = profile.get("role", "").title()

# ==================================================
# SIDEBAR BRANDING
# ==================================================

st.sidebar.markdown(
    """
    <div style="padding:12px 5px 15px;">
        <h2 style="font-size:21px; margin:0;">
            🎓 Campus SkillTrack
        </h2>
        <p style="font-size:12px; color:#CBD5E1;">
            FACEPrep Campus<br>
            SDNB Vaishnav College
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

st.sidebar.markdown(f"**{user_name}**")
st.sidebar.caption(f"Role: {user_role}")

if st.sidebar.button(
    "🚪 Logout",
    use_container_width=True
):

    try:
        auth_client.auth.sign_out()
    except Exception:
        pass

    st.session_state.logged_in = False
    st.session_state.access_token = None
    st.session_state.refresh_token = None
    st.session_state.user_profile = None

    st.rerun()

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
        ))

    else:
        missing_pages.append(page_info["file"])

# ==================================================
# VALIDATE PAGES
# ==================================================

if not navigation_pages:
    st.error("No page files found.")
    st.stop()

if missing_pages:
    st.sidebar.warning(
        "Missing pages:\n" + "\n".join(missing_pages)
    )

# ==================================================
# FOOTER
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
