import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from config import DB_CONFIG

@st.cache_resource
def get_engine():
    return create_engine(f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['pass']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['name']}")

def get_data(query, params=None):
    with get_engine().connect() as conn:
        return pd.read_sql(text(query), conn, params=params)

def execute_sql(query, params=None):
    with get_engine().begin() as conn:
        conn.execute(text(query), params)

def log_activity(action, details=""):
    try:
        user = st.session_state.get('username', 'unknown')
        execute_sql("INSERT INTO app.user_logs (username, action, details) VALUES (:u, :a, :d)", 
                   {'u': user, 'a': action, 'd': details})
    except Exception as e:
        print(f"Log Error: {e}")