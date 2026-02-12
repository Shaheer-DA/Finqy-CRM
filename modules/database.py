import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from config import DB_CONFIG

@st.cache_resource
def get_engine():
    """Returns the SQLAlchemy engine for the PostgreSQL database."""
    return create_engine(f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['pass']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['name']}")

def get_data(query, params=None):
    """Fetches data, automatically enforcing org_id isolation for non-admin queries."""
    if params is None:
        params = {}
    
    # Fallback: If session doesn't have org_id yet, try to fetch the first available one
    if 'org_id' not in st.session_state:
        try:
            with get_engine().connect() as conn:
                # This logic is specific to your single-org setup to prevent crashes
                res = conn.execute(text("SELECT id FROM app.organizations LIMIT 1")).fetchone()
                st.session_state['org_id'] = res[0] if res else None
        except Exception as e:
            print(f"Org Fetch Error: {e}")
            st.session_state['org_id'] = None

    # Automatically inject the organization ID from the session into the query params
    params['org'] = st.session_state.get('org_id')
    
    with get_engine().connect() as conn:
        return pd.read_sql(text(query), conn, params=params)

def execute_sql(query, params=None):
    """Executes a SQL statement (INSERT, UPDATE, DELETE)."""
    if params is None:
        params = {}
        
    with get_engine().begin() as conn:
        conn.execute(text(query), params)

def log_activity(action, details=""):
    """Logs activity with org_id for multi-tenant auditing."""
    try:
        user = st.session_state.get('username', 'unknown')
        org_id = st.session_state.get('org_id')
        
        # Ensure org_id is an integer or None (handle 'N/A' display case)
        if not isinstance(org_id, int):
            org_id = None
            
        execute_sql(
            "INSERT INTO app.user_logs (username, action, details, org_id) VALUES (:u, :a, :d, :o)", 
            {'u': user, 'a': action, 'd': details, 'o': org_id}
        )
    except Exception as e:
        print(f"Log Error: {e}")