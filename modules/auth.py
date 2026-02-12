import streamlit as st
from config import ADMIN_USER, ADMIN_PASS
from modules.database import get_data, log_activity

def check_session():
    if 'auth_status' not in st.session_state:
        st.session_state['auth_status'] = False
    return st.session_state['auth_status']

def render_login():
    # ... existing CSS and UI logic
    if st.button("Login", use_container_width=True, type="primary"):
        # Attempt to find user and their organization in DB
        try:
            # Join with users to get the role and org_id
            query = "SELECT role, password, org_id FROM app.users WHERE username = :u"
            res = get_data(query, {'u': user})
            
            if not res.empty and res.iloc[0]['password'] == pw:
                st.session_state['auth_status'] = True
                st.session_state['username'] = user
                st.session_state['role'] = res.iloc[0]['role']
                st.session_state['org_id'] = res.iloc[0]['org_id'] # Store the Org ID
                log_activity("LOGIN", f"User {user} logged in")
                st.rerun()
            else:
                st.error("Invalid username or password")
        except Exception as e:
            st.error("Authentication service unavailable")