
import os
import streamlit as st
from dotenv import load_dotenv
from supabase import create_client

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")


@st.cache_resource
def get_supabase():

    if not SUPABASE_URL or not SUPABASE_KEY:
        st.error(
            "Supabase credentials are missing. "
            "Please check your .env file."
        )
        st.stop()

    try:
        client = create_client(
            SUPABASE_URL,
            SUPABASE_KEY
        )
        return client

    except Exception as error:
        st.error(f"Supabase connection failed: {error}")
        st.stop()


supabase = get_supabase()


def get_all_records(table_name):

    try:
        response = (
            supabase
            .table(table_name)
            .select("*")
            .execute()
        )

        return response.data

    except Exception as error:
        st.error(f"Error retrieving {table_name}: {error}")
        return []


def insert_record(table_name, data):

    try:
        response = (
            supabase
            .table(table_name)
            .insert(data)
            .execute()
        )

        return response.data

    except Exception as error:
        st.error(f"Error inserting data: {error}")
        return None


def update_record(table_name, record_id, data):

    try:
        response = (
            supabase
            .table(table_name)
            .update(data)
            .eq("id", record_id)
            .execute()
        )

        return response.data

    except Exception as error:
        st.error(f"Error updating data: {error}")
        return None
