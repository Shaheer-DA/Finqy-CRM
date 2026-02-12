import streamlit as st
from modules.auth import check_session, render_login
from modules.database import log_activity
from pages_logics import campaign, customer360, admin

def load_css():
    """Loads the global SaaS stylesheet."""
    try:
        with open("assets/styles.css") as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        # Fallback if file is missing during dev
        pass

def main():
    # 1. Page Config (Must be the very first command)
    st.set_page_config(
        page_title="Finqy Portal", 
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # 2. Load Global Theme (Applies to Login & Main App)
    load_css()
    
    # 3. Security Gatekeeper
    if not check_session():
        render_login()
        return # Stop execution here if not logged in
    
    # 4. Main Application Context
    role = st.session_state.get('role', 'rm')
    username = st.session_state.get('username', 'User')
    org_id = st.session_state.get('org_id', 'N/A')
    
    with st.sidebar:
        st.markdown(f"### 👤 {username}")
        # Display Org ID to confirm Multi-Tenancy is active
        st.caption(f"Role: {role} | Org ID: {org_id}")
        st.divider()
        
        # Role-Based Navigation Menu
        opts = []
        if role == 'super_admin': 
            opts = ["Campaign Extractor", "Customer 360", "User Manager"]
        elif role == 'admin': 
            opts = ["Campaign Extractor", "Customer 360"]
        elif role == 'rm': 
            opts = ["Customer 360"]
        
        nav = st.radio("Navigation", opts + ["Logout"], key="main_nav")
        
        if nav == "Logout":
            log_activity("LOGOUT", "User logged out")
            # CRITICAL: Clear all session keys (filters, counts, loaded IDs) on logout
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.session_state['auth_status'] = False
            st.rerun()

    # 5. Page Routing
    if nav == "Campaign Extractor": 
        campaign.render_page()
    elif nav == "Customer 360": 
        customer360.render_page()
    elif nav == "User Manager": 
        admin.render_page()

if __name__ == "__main__":
    main()