
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

from database import supabase


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="CampusSkill Tracker",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv(BASE_DIR / ".env")


# ==================================================
# 2. LOAD CSS
# ==================================================

css_path = BASE_DIR / "styles" / "style.css"

if css_path.exists():
    css_content = css_path.read_text(encoding="utf-8")
    st.markdown(
        f"<style>{css_content}</style>",
        unsafe_allow_html=True
    )


# ==================================================
# 3. CUSTOM LOGIN PAGE CSS
# ==================================================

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
    font-size: 42px;
    font-weight: 800;
    color: #172554;
    line-height: 1.2;
    margin-bottom: 12px;
}

.brand-subtitle {
    font-size: 17px;
    color: #475569;
    line-height: 1.8;
}

.brand-tag {
    color: #2563eb;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 2px;
}

.login-heading {
    font-size: 28px;
    font-weight: 750;
    color: #172554;
}

.login-caption {
    color: #64748b;
    font-size: 14px;
}

.stButton > button {
    border-radius: 9px;
    font-weight: 600;
    min-height: 42px;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==================================================
# 4. PAGE LIST
# ==================================================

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


# ==================================================
# 5. ROLE-BASED ACCESS
# ==================================================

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


# ==================================================
# 6. SESSION STATE
# ==================================================

if "user_profile" not in st.session_state:
    st.session_state.user_profile = None

if "login_mode" not in st.session_state:
    st.session_state.login_mode = "Faculty"


# ==================================================
# 7. AUTHENTICATION FUNCTIONS
# ==================================================

def clear_login_session():

    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    st.session_state.user_profile = None
    st.session_state.login_mode = "Faculty"


def get_profile(user_id):

    try:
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

    except Exception as error:
        st.error(f"Unable to retrieve profile: {error}")
        return None


def send_password_reset(email):

    if not email or not email.strip():
        st.warning("Please enter your registered email address.")
        return

    try:
        supabase.auth.reset_password_for_email(
            email.strip()
        )

        st.success(
            "If this email is registered, "
            "you will receive a password reset link."
        )

        st.info(
            "Please check your inbox and spam folder."
        )

    except Exception as error:
        st.error(f"Unable to send reset email: {error}")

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
                "Your profile was not found. "
                "Please contact the administrator."
            )
            clear_login_session()
            return

        if not profile.get("is_active", False):
            st.warning(
                "Your account is awaiting Admin approval."
            )
            clear_login_session()
            return

        actual_role = str(profile.get("role", "")).lower()

        if selected_role == "Admin" and actual_role != "admin":
            st.error("This account does not have Admin access.")
            clear_login_session()
            return

        if selected_role == "Faculty" and actual_role not in [
            "mentor",
            "management"
        ]:
            st.error("This account does not have Faculty access.")
            clear_login_session()
            return

        st.session_state.user_profile = profile

        st.success("Login successful!")
        st.rerun()

    except Exception as error:
        st.error(f"Login error: {error}")


# ==================================================
# 8. FACULTY SIGNUP
# ==================================================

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

            # Avoid retaining a signup session as an active login.
            try:
                supabase.auth.sign_out()
            except Exception:
                pass

            st.success(
                "Registration submitted successfully!"
            )

            st.info(
                "Your account requires Admin approval "
                "before you can log in."
            )

        else:
            st.error("Registration could not be completed.")

    except Exception as error:
        st.error(f"Signup error: {error}")


# ==================================================
# 9. LOGIN AND SIGNUP HOME PAGE
# ==================================================

def home_page():

    left, right = st.columns(
        [1.15, 0.85],
        gap="large"
    )

    # ---------------- LEFT BRANDING ----------------

    with left:

        st.write("")
        st.write("")
        st.write("")

        st.markdown(
            '<div class="brand-tag">'
            'FACEPREP CAMPUS × SDNB VAISHNAV COLLEGE'
            '</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="brand-title">'
            'CampusSkill<br>Tracker'
            '</div>',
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
        - Manage marks and assessments.
        - Review student performance.
        - Generate weekly progress reports.
        """)

        st.write("")
        st.caption(
            "Empowering students through structured skill development."
        )

    # ---------------- RIGHT LOGIN CARD ----------------

    with right:

        st.write("")
        st.write("")

        st.markdown(
            '<div class="login-heading">Welcome Back</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="login-caption">'
            'Sign in to continue to your workspace.'
            '</div>',
            unsafe_allow_html=True
        )

        login_tab, signup_tab = st.tabs([
            "LOGIN",
            "FACULTY SIGN UP"
        ])

        # ---------------- LOGIN TAB ----------------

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
                    st.warning(
                        "Please enter your email and password."
                    )

                else:
                    login_user(
                        email,
                        password,
                        selected_role
                    )
	
            if st.button(
                "Forgot Password?",
                key="forgot_password",
                use_container_width=True
            ):
                if not email:
                    st.warning(
                        "Enter your registered email address first."
                    )
                else:
                    send_password_reset(email)

        # ---------------- SIGNUP TAB ----------------

        with signup_tab:

            st.markdown("### Faculty Registration")

            st.caption(
                "Register your faculty account. "
                "Admin approval is required."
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

                if not faculty_name.strip() or not faculty_email.strip():
                    st.warning("Please complete all fields.")

                elif len(faculty_password) < 6:
                    st.warning(
                        "Password must contain at least 6 characters."
                    )

                elif faculty_password != confirm_password:
                    st.error("Passwords do not match.")

                else:
                    signup_user(
                        faculty_name.strip(),
                        faculty_email.strip(),
                        faculty_password
                    )


# ==================================================
# 10. AUTHENTICATED APPLICATION
# ==================================================

def application_page():

    profile = st.session_state.user_profile

    role = str(profile.get("role", "")).lower()

    if role not in ROLE_PAGES:

        st.error("Your account does not have an authorised role.")

        if st.button("Logout"):
            clear_login_session()
            st.rerun()

        st.stop()

    allowed_pages = ROLE_PAGES[role]

    navigation_pages = []
    page_objects = {}

    # Build navigation from existing page files.
    for page_name in allowed_pages:

        page_path, page_icon = PAGES[page_name]
        full_path = BASE_DIR / page_path

        if not full_path.exists():
            st.warning(f"Page file not found: {page_path}")
            continue

        page = st.Page(
            str(full_path),
            title=page_name,
            icon=page_icon
        )

        navigation_pages.append(page)
        page_objects[page_name] = page

    if not navigation_pages:
        st.error("No pages are available for your account.")
        st.stop()

    # Register all pages before rendering sidebar controls.
    selected_page = st.navigation(
        navigation_pages,
        position="sidebar"
    )

    # ---------------- SIDEBAR ----------------

    with st.sidebar:

        st.markdown("## 🎓 CampusSkill Tracker")

        st.caption("Skill Development Management")

        st.divider()

        st.markdown("### User Profile")

        st.write(
            profile.get("display_name") or "User"
        )

        st.caption(
            profile.get("email", "")
        )

        st.info(f"Role: {role.upper()}")

        st.divider()

        # Back to Dashboard
        if "Dashboard" in page_objects:

            st.page_link(
                page_objects["Dashboard"],
                label="Back to Dashboard",
                icon="🏠"
            )

        st.divider()

        # Logout
        if st.button(
            "Logout",
            use_container_width=True,
            type="secondary"
        ):

            clear_login_session()
            st.rerun()

        st.caption("FACEPrep Campus | CampusSkill Tracker")

    # ---------------- SELECTED PAGE ----------------

    selected_page.run()


# ==================================================
# 11. MAIN APPLICATION ROUTER
# ==================================================

if st.session_state.user_profile is None:

    login_navigation = st.navigation(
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

    login_navigation.run()

else:

    application_page()
