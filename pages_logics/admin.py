import streamlit as st
import pandas as pd
from modules.database import get_data, execute_sql, log_activity

def render_page():
    # 1. Role Verification (Security)
    if st.session_state.get('role') not in ['admin', 'super_admin']:
        st.error("⛔ Access Denied: You do not have permission to view this page.")
        return

    st.title("⚙️ Organization Settings")
    
    # Get Current Org ID
    current_org = st.session_state.get('org_id')
    
    # 2. Tabs for better organization
    tab_users, tab_logs, tab_settings = st.tabs(["👥 Team Management", "📜 Audit Logs", "🏢 Organization"])

    # --- TAB 1: Team Management ---
    with tab_users:
        c1, c2 = st.columns([1, 2])
        
        # A. Create New User
        with c1:
            with st.container(border=True):
                st.subheader("Add Team Member")
                with st.form("add_user_form", clear_on_submit=True):
                    new_u = st.text_input("Username")
                    new_p = st.text_input("Password", type="password")
                    new_r = st.selectbox("Role", ["rm", "admin"])
                    
                    if st.form_submit_button("Create User", type="primary", use_container_width=True):
                        if new_u and new_p:
                            try:
                                # MULTI-TENANCY: Force new user into current Org
                                execute_sql(
                                    "INSERT INTO app.users (username, password, role, org_id) VALUES (:u, :p, :r, :o)",
                                    {'u': new_u, 'p': new_p, 'r': new_r, 'o': current_org}
                                )
                                st.success(f"✅ User {new_u} created!")
                                log_activity("CREATE_USER", f"Created user {new_u} as {new_r}")
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error: {e}")
                        else:
                            st.warning("Username and Password required.")

        # B. List Existing Users
        with c2:
            st.subheader("Current Team")
            # MULTI-TENANCY: Only show users from MY org
            users = get_data(
                "SELECT id, username, role, created_at FROM app.users WHERE org_id = :org ORDER BY created_at DESC", 
                {'org': current_org}
            )
            
            if not users.empty:
                st.dataframe(
                    users, 
                    use_container_width=True, 
                    hide_index=True,
                    column_config={
                        "created_at": st.column_config.DatetimeColumn("Joined", format="D MMM YYYY")
                    }
                )
            else:
                st.info("No other users found in this organization.")

    # --- TAB 2: Audit Logs ---
    with tab_logs:
        st.subheader("System Activity")
        # MULTI-TENANCY: Only show logs for MY org
        logs = get_data(
            """SELECT username, action, details, timestamp 
               FROM app.user_logs 
               WHERE org_id = :org 
               ORDER BY timestamp DESC LIMIT 100""", 
            {'org': current_org}
        )
        
        if not logs.empty:
            st.dataframe(
                logs, 
                use_container_width=True, 
                hide_index=True,
                column_config={
                    "timestamp": st.column_config.DatetimeColumn("Time", format="D MMM, HH:mm")
                }
            )
        else:
            st.info("No activity recorded yet.")

    # --- TAB 3: Organization Info ---
    with tab_settings:
        try:
            org_info = get_data("SELECT * FROM app.organizations WHERE id = :org", {'org': current_org}).iloc[0]
            st.subheader(f"🏢 {org_info['org_name']}")
            st.caption(f"Organization ID: {current_org}")
            st.info("To update organization details or billing information, please contact Super Admin.")
        except:
            st.error("Organization details not found.")