import streamlit as st
from config import ADMIN_USER, ADMIN_PASS
from modules.database import get_data, log_activity

def check_session():
    if 'auth_status' not in st.session_state:
        st.session_state['auth_status'] = False
    return st.session_state['auth_status']

def render_login():
    st.markdown("""
        <style>
        .login-container {
            display: flex;
            justify-content: center;
            align-items: center;
            height: 80vh;
        }
        .login-box {
            background: #1e293b;
            padding: 3rem;
            border-radius: 16px;
            border: 1px solid #334155;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
            width: 100%;
            max-width: 400px;
        }
        </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<div class="login-box">', unsafe_allow_html=True)
        st.title("🔐 Finqy Portal")
        st.caption("Enter your credentials to access the CRM")
        st.divider()
        
        user = st.text_input("Username", placeholder="e.g. admin")
        pw = st.text_input("Password", type="password", placeholder="••••••••")
        
        if st.button("Login", use_container_width=True, type="primary"):
            if user == ADMIN_USER and pw == ADMIN_PASS:
                st.session_state['auth_status'] = True
                st.session_state['username'] = user
                st.session_state['role'] = 'super_admin'
                log_activity("LOGIN", "Admin logged in successfully")
                st.rerun()
            else:
                # Attempt to find user in DB
                try:
                    query = "SELECT role, password FROM app.users WHERE username = :u"
                    res = get_data(query, {'u': user})
                    if not res.empty and res.iloc[0]['password'] == pw:
                        st.session_state['auth_status'] = True
                        st.session_state['username'] = user
                        st.session_state['role'] = res.iloc[0]['role']
                        log_activity("LOGIN", f"User {user} logged in")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
                except Exception as e:
                    st.error("Authentication service unavailable")
        st.markdown('</div>', unsafe_allow_html=True)
