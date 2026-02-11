import streamlit as st
from modules.database import log_activity, get_data

def render_page():
    st.title("⚙️ User Management")
    st.info("User management and system configuration.")
    
    tabs = st.tabs(["Users", "System Logs", "Settings"])
    
    with tabs[0]:
        st.subheader("Manage Users")
        try:
            users_df = get_data("SELECT username, role FROM app.users")
            st.dataframe(users_df, use_container_width=True)
        except:
            st.warning("Could not fetch user list. Ensure 'app.users' table exists.")
            
    with tabs[1]:
        st.subheader("Recent Activity")
        try:
            logs_df = get_data("SELECT * FROM app.user_logs ORDER BY created_at DESC LIMIT 50")
            st.dataframe(logs_df, use_container_width=True)
        except:
            st.warning("Could not fetch logs.")
            
    with tabs[2]:
        st.subheader("System Settings")
        st.toggle("Maintenance Mode", value=False)
