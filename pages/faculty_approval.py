
import streamlit as st

from database import (
    get_pending_faculty,
    approve_faculty,
    get_all_departments
)

st.title("👩‍🏫 Faculty Approval")

st.caption(
    "Review and approve new faculty registrations."
)

profile = st.session_state.get("user_profile", {})

if str(profile.get("role", "")).lower() != "admin":
    st.error("Only administrators can access this page.")
    st.stop()

pending = get_pending_faculty()

if not pending:
    st.success("No pending faculty registrations.")
    st.stop()

departments = get_all_departments()

department_options = {
    dept["department_name"]: dept["id"]
    for dept in departments
    if dept.get("department_name")
}

for faculty in pending:

    with st.container(border=True):

        st.subheader(
            faculty.get("display_name") or "New Faculty"
        )

        st.write("Email:", faculty.get("email"))

        user_id = faculty.get("id")

        selected_department = st.selectbox(
            "Assign Department",
            ["Select Department"] + list(department_options.keys()),
            key=f"department_{user_id}"
        )

        if st.button(
            "APPROVE FACULTY",
            key=f"approve_{user_id}",
            type="primary"
        ):

            if selected_department == "Select Department":
                st.warning("Please select a department.")

            else:

                result = approve_faculty(
                    user_id,
                    department_options[selected_department]
                )

                if result:
                    st.success("Faculty approved successfully.")
                    st.rerun()
