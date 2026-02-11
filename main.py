import streamlit as st
from modules.auth import check_session, render_login
from modules.database import log_activity
from pages_logics import campaign, customer360, admin

def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

def main():
    st.set_page_config(layout="wide", page_title="Finqy Portal")
    load_css()
    
    if not check_session():
        render_login()
        return
    
    role = st.session_state['role']
    
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.get('username')}")
        st.caption(f"Role: {role}")
        st.divider()
        
        opts = []
        if role == 'super_admin': opts = ["Campaign Extractor", "Customer 360", "User Manager"]
        elif role == 'admin': opts = ["Campaign Extractor", "Customer 360"]
        elif role == 'rm': opts = ["Customer 360"]
        
        nav = st.radio("Navigation", opts + ["Logout"], key="main_nav")
        if nav == "Logout":
            log_activity("LOGOUT", "User logged out")
            st.session_state['auth_status'] = False
            st.rerun()

    if nav == "Campaign Extractor": campaign.render_page()
    elif nav == "Customer 360": customer360.render_page()
    elif nav == "User Manager": admin.render_page()

if __name__ == "__main__":
    main()