
import os
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from supabase import create_client


# --------------------------------------------------
# ENVIRONMENT VARIABLES
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

# Load local .env file
load_dotenv(BASE_DIR / ".env", override=True)


def get_setting(key):
    """Read settings from Streamlit Cloud Secrets or local .env."""

    # First try Streamlit secrets
    try:
        value = st.secrets.get(key)
        if value:
            return str(value).strip()
    except Exception:
        pass

    # Then try local environment variables
    value = os.getenv(key)

    if value:
        return str(value).strip()

    return None


# IMPORTANT: Use variable names, NOT actual credentials
SUPABASE_URL = get_setting("https://lysglfuklntastmjnfco.supabase.co")
SUPABASE_KEY = get_setting("sb_publishable_SDjvtuKaIDVlDN9ugnGAgg_X-ykM_Id")


# --------------------------------------------------
# SUPABASE CONNECTION
# --------------------------------------------------

@st.cache_resource
def get_supabase():

    if not SUPABASE_URL or not SUPABASE_KEY:
        st.error(
            "Supabase configuration is missing. "
            f"URL detected: {bool(SUPABASE_URL)} | "
            f"Key detected: {bool(SUPABASE_KEY)}"
        )
        st.stop()

    try:
        client = create_client(
            SUPABASE_URL,
            SUPABASE_KEY
        )

        return client

    except Exception as error:
        st.error(f"Unable to connect to Supabase: {error}")
        st.stop()


# Shared Supabase client
supabase = get_supabase()


def get_authenticated_supabase(access_token, refresh_token):
    """Create a client with the authenticated user's session."""

    if not SUPABASE_URL or not SUPABASE_KEY:
        raise ValueError("Supabase configuration is missing.")

    client = create_client(
        SUPABASE_URL,
        SUPABASE_KEY
    )

    client.auth.set_session(
        access_token,
        refresh_token
    )

    return client


# --------------------------------------------------
# PROFILE FUNCTIONS
# --------------------------------------------------

def get_user_profile(user_id):

    try:
        response = (
            supabase.table("profiles")
            .select("*")
            .eq("id", user_id)
            .limit(1)
            .execute()
        )

        return response.data[0] if response.data else None

    except Exception as error:
        print(f"Profile retrieval error: {error}")
        return None


def get_current_profile(user_id):
    return get_user_profile(user_id)


def get_all_users():
    return get_all_records("profiles")


# --------------------------------------------------
# FACULTY APPROVAL
# --------------------------------------------------

def get_pending_faculty():

    try:
        response = (
            supabase.table("profiles")
            .select("*")
            .eq("is_active", False)
            .in_("role", ["mentor", "management"])
            .execute()
        )

        return response.data or []

    except Exception as error:
        st.error(f"Unable to retrieve pending faculty: {error}")
        return []


def approve_faculty(user_id, department_id=None):

    try:
        update_data = {
            "is_active": True
        }

        if department_id is not None:
            update_data["department_id"] = department_id

        response = (
            supabase.table("profiles")
            .update(update_data)
            .eq("id", user_id)
            .in_("role", ["mentor", "management"])
            .execute()
        )

        return bool(response.data)

    except Exception as error:
        st.error(f"Faculty approval failed: {error}")
        return False


def deactivate_faculty(user_id):

    try:
        response = (
            supabase.table("profiles")
            .update({"is_active": False})
            .eq("id", user_id)
            .in_("role", ["mentor", "management"])
            .execute()
        )

        return bool(response.data)

    except Exception as error:
        st.error(f"Unable to deactivate faculty: {error}")
        return False


# --------------------------------------------------
# DEPARTMENT FUNCTIONS
# --------------------------------------------------

def get_all_departments():
    return get_all_records("departments")


def add_department(data):
    return insert_record("departments", data)


def update_department(department_id, data):
    return update_record("departments", department_id, data)


def delete_department(department_id):
    return delete_record("departments", department_id)


# --------------------------------------------------
# GENERIC DATABASE FUNCTIONS
# --------------------------------------------------

def get_all_records(table_name):

    try:
        response = (
            supabase.table(table_name)
            .select("*")
            .execute()
        )

        return response.data or []

    except Exception as error:
        print(f"Error retrieving {table_name}: {error}")
        return []


def get_record_by_id(table_name, record_id):

    try:
        response = (
            supabase.table(table_name)
            .select("*")
            .eq("id", record_id)
            .limit(1)
            .execute()
        )

        return response.data[0] if response.data else None

    except Exception as error:
        print(f"Error retrieving record: {error}")
        return None


def insert_record(table_name, data):

    try:
        response = (
            supabase.table(table_name)
            .insert(data)
            .execute()
        )

        return response.data

    except Exception as error:
        st.error(f"Unable to insert record into {table_name}: {error}")
        return None


def update_record(table_name, record_id, data):

    try:
        response = (
            supabase.table(table_name)
            .update(data)
            .eq("id", record_id)
            .execute()
        )

        return response.data

    except Exception as error:
        st.error(f"Unable to update {table_name}: {error}")
        return None


def delete_record(table_name, record_id):

    try:
        response = (
            supabase.table(table_name)
            .delete()
            .eq("id", record_id)
            .execute()
        )

        return response.data

    except Exception as error:
        st.error(f"Unable to delete from {table_name}: {error}")
        return None


# --------------------------------------------------
# TABLE COUNT
# --------------------------------------------------

def get_table_count(table_name):

    try:
        response = (
            supabase.table(table_name)
            .select("*")
            .execute()
        )

        return len(response.data or [])

    except Exception as error:
        print(f"Count error for {table_name}: {error}")
        return None
