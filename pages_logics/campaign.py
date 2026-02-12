import streamlit as st
import pandas as pd
import json
import io
from modules.database import get_data, execute_sql, log_activity
from modules.components import render_audience_card, render_unified_filter_card

# --- HELPER FUNCTIONS ---

def get_presets():
    """Fetch list of saved campaigns for the specific organization."""
    try: 
        # MULTI-TENANCY: Filter by org_id
        return get_data(
            "SELECT id, campaign_name FROM app.campaign_presets WHERE org_id = :org ORDER BY created_at DESC", 
            {'org': st.session_state.get('org_id')}
        )
    except: 
        return pd.DataFrame()

def load_preset(pid):
    """Fetch specific campaign details ensuring it belongs to the organization."""
    # MULTI-TENANCY: Added org_id check to prevent unauthorized ID access
    d = get_data(
        "SELECT * FROM app.campaign_presets WHERE id=:id AND org_id = :org", 
        {'id': pid, 'org': st.session_state.get('org_id')}
    )
    return d.iloc[0] if not d.empty else None

def manage_campaign(action, name=None, cid=None, msg=None, filters=None, cols=None, sub_cats=None, pid=None, demo_filters=None):
    """Handle Save, Update, and Delete operations for campaigns with org isolation."""
    data = {
        'main_filters': filters, 
        'sub_categories': sub_cats,
        'demo_filters': demo_filters or {}
    }
    org_id = st.session_state.get('org_id') #
    
    try:
        if action == "SAVE":
            # MULTI-TENANCY: Save with org_id
            execute_sql(
                "INSERT INTO app.campaign_presets (campaign_name, campaign_id, template_message, selected_filters, selected_columns, org_id) "
                "VALUES (:n, :c, :m, :f, :cols, :org)",
                {'n':name, 'c':cid, 'm':msg, 'f':json.dumps(data), 'cols':json.dumps(cols), 'org': org_id}
            )
            st.toast("Saved New Campaign!", icon="💾")
            log_activity("SAVE_PRESET", f"Saved campaign {name}")
            
        elif action == "UPDATE":
            # MULTI-TENANCY: Update only if it belongs to the org
            execute_sql(
                "UPDATE app.campaign_presets SET campaign_name=:n, template_message=:m, selected_filters=:f, selected_columns=:cols "
                "WHERE id=:id AND org_id = :org",
                {'n':name, 'm':msg, 'f':json.dumps(data), 'cols':json.dumps(cols), 'id':pid, 'org': org_id}
            )
            st.toast("Campaign Updated!", icon="✅")
            log_activity("UPDATE_PRESET", f"Updated campaign {name}")
            
        elif action == "DELETE":
            # MULTI-TENANCY: Delete only if it belongs to the org
            execute_sql("DELETE FROM app.campaign_presets WHERE id=:id AND org_id = :org", {'id':pid, 'org': org_id})
            st.toast("Deleted!", icon="🗑️")
            st.rerun()
    except Exception as e: 
        st.error(f"Error: {e}")

# --- MAIN PAGE RENDERER ---

def render_page():
    # 1. Initialize Session State
    defaults = {
        'camp_filters': {}, 'camp_subcats': {}, 'camp_cols': [], 
        'camp_msg': "", 'loaded_name': "", 'loaded_id': None, 'camp_demo': {},
        'audience_count': 0, 'auto_run': False, 'data_level': "Customer Level",
        'reset_trigger': 0 
    }
    for k, v in defaults.items():
        if k not in st.session_state: st.session_state[k] = v

    # Org ID from auth session
    current_org = st.session_state.get('org_id')

    # 2. Sidebar: Campaign Manager
    with st.sidebar:
        st.divider()
        st.subheader("📂 Campaign Manager")
        presets = get_presets()
        
        if not presets.empty:
            pmap = {p['campaign_name']: p['id'] for p in presets.to_dict('records')}
            current_reset = st.session_state.get('reset_trigger', 0)
            
            sel = st.selectbox(
                "Select Campaign", 
                ["-- New --"] + list(pmap.keys()), 
                key=f"sb_sel_{current_reset}"
            )
            
            if sel != "-- New --":
                c1, c2 = st.columns(2)
                with c1:
                    if st.button("📥 Load", type="primary", use_container_width=True):
                        d = load_preset(pmap[sel])
                        if d is not None:
                            fd = d['selected_filters']
                            if isinstance(fd, str): fd = json.loads(fd)
                            cols_data = d['selected_columns']
                            if isinstance(cols_data, str): cols_data = json.loads(cols_data)

                            st.session_state.update({
                                'camp_filters': fd.get('main_filters', {}),
                                'camp_subcats': fd.get('sub_categories', {}),
                                'camp_demo': fd.get('demo_filters', {}),
                                'camp_cols': cols_data,
                                'camp_msg': d['template_message'],
                                'loaded_name': sel,
                                'loaded_id': pmap[sel],
                                'auto_run': True
                            })
                            st.rerun()
                with c2:
                    if st.button("🗑️ Del", use_container_width=True): 
                        manage_campaign("DELETE", pid=pmap[sel])

    # 3. Main Header & Controls
    col_title, col_count = st.columns([2, 1])
    with col_title:
        st.title("📢 Campaign Data Extractor")
    
    with col_count:
        has_filters = bool(st.session_state['camp_filters'] or st.session_state['camp_demo'])
        try: 
            # MULTI-TENANCY: Show base count only for this org
            total_base = get_data("SELECT COUNT(*) FROM app.customers WHERE org_id = :org", {'org': current_org}).iloc[0,0]
        except: 
            total_base = 0

        display_val = st.session_state['audience_count'] if has_filters else total_base
        label_ext = "Targeted Customers" if has_filters else "Total Base"
        render_audience_card(display_val, label_ext)
    
    col_reset, col_level = st.columns([1, 1])
    with col_reset:
        if st.button("🔄 Reset All Filters", type="secondary"):
            st.session_state.update({
                'camp_filters': {}, 'camp_subcats': {}, 'camp_demo': {},
                'audience_count': 0, 'camp_cols': [], 'loaded_name': "",
                'loaded_id': None, 'camp_msg': "",
                'reset_trigger': st.session_state.get('reset_trigger', 0) + 1
            })
            keys_to_clear = [k for k in st.session_state.keys() if k.startswith(("c_", "s_", "demo_", "col_sel"))]
            for k in keys_to_clear: del st.session_state[k]
            st.rerun()
            
    with col_level:
        st.session_state['data_level'] = st.radio(
            "Extract Data Level:", ["Customer Level", "Credit-Line Level"], 
            horizontal=True, label_visibility="collapsed", key="lvl_toggle"
        )

    # 4. Demographic Filters (Multi-tenant restricted)
    st.subheader("👥 Demographic Filters")
    with st.container(border=True):
        try:
            # MULTI-TENANCY: Filter dropdown options by org data
            state_opts = sorted([x for x in get_data("SELECT DISTINCT state_mapped FROM app.customers WHERE org_id = :org AND state_mapped IS NOT NULL", {'org': current_org}).iloc[:,0].tolist()])
            city_opts = sorted([x for x in get_data("SELECT DISTINCT city FROM app.customers WHERE org_id = :org AND city IS NOT NULL", {'org': current_org}).iloc[:,0].tolist()])
            zone_opts = sorted([x for x in get_data("SELECT DISTINCT zone_mapped FROM app.customers WHERE org_id = :org AND zone_mapped IS NOT NULL", {'org': current_org}).iloc[:,0].tolist()])
        except: 
            state_opts, city_opts, zone_opts = [], [], []

        age_opts = ['18-25', '26-35', '36-45', '46-60', '60+', 'Unknown']
        cibil_opts = ['(750+)', '(700-750)', '(650-700)', '(<650)', 'NTC/New']
        saved_demo = st.session_state.get('camp_demo', {})
        
        def validate(selection, options):
            return [x for x in selection if x in options]

        current_reset = st.session_state.get('reset_trigger', 0)
        d1, d2, d3, d4, d5 = st.columns(5)
        with d1: sel_age = st.multiselect("Age", age_opts, default=validate(saved_demo.get('age', []), age_opts), key=f"demo_age_{current_reset}", placeholder="All")
        with d2: sel_score = st.multiselect("Score", cibil_opts, default=validate(saved_demo.get('cibil', []), cibil_opts), key=f"demo_cibil_{current_reset}", placeholder="All")
        with d3: sel_state = st.multiselect("State", state_opts, default=validate(saved_demo.get('state', []), state_opts), key=f"demo_state_{current_reset}", placeholder="All")
        with d4: sel_city = st.multiselect("City", city_opts, default=validate(saved_demo.get('city', []), city_opts), key=f"demo_city_{current_reset}", placeholder="All")
        with d5: sel_zone = st.multiselect("Zone", zone_opts, default=validate(saved_demo.get('zone', []), zone_opts), key=f"demo_zone_{current_reset}", placeholder="All")

    # 5. Product Grid (Multi-tenant restricted stats)
    st.subheader("🏦 Product Filters")
    stats_sql = """
        SELECT 
            SUM(CASE WHEN status_pl='Active' THEN 1 ELSE 0 END) as pl_act, SUM(CASE WHEN status_pl='Closed' THEN 1 ELSE 0 END) as pl_cls, SUM(CASE WHEN status_pl='NA' THEN 1 ELSE 0 END) as pl_na,
            SUM(CASE WHEN status_hl='Active' THEN 1 ELSE 0 END) as hl_act, SUM(CASE WHEN status_hl='Closed' THEN 1 ELSE 0 END) as hl_cls, SUM(CASE WHEN status_hl='NA' THEN 1 ELSE 0 END) as hl_na,
            SUM(CASE WHEN status_auto='Active' THEN 1 ELSE 0 END) as auto_act, SUM(CASE WHEN status_auto='Closed' THEN 1 ELSE 0 END) as auto_cls, SUM(CASE WHEN status_auto='NA' THEN 1 ELSE 0 END) as auto_na,
            SUM(CASE WHEN status_bl='Active' THEN 1 ELSE 0 END) as bl_act, SUM(CASE WHEN status_bl='Closed' THEN 1 ELSE 0 END) as bl_cls, SUM(CASE WHEN status_bl='NA' THEN 1 ELSE 0 END) as bl_na,
            SUM(CASE WHEN status_gl='Active' THEN 1 ELSE 0 END) as gl_act, SUM(CASE WHEN status_gl='Closed' THEN 1 ELSE 0 END) as gl_cls, SUM(CASE WHEN status_gl='NA' THEN 1 ELSE 0 END) as gl_na,
            SUM(CASE WHEN status_cc='Active' THEN 1 ELSE 0 END) as cc_act, SUM(CASE WHEN status_cc='Closed' THEN 1 ELSE 0 END) as cc_cls, SUM(CASE WHEN status_cc='NA' THEN 1 ELSE 0 END) as cc_na
        FROM app.customers WHERE org_id = :org
    """
    try: s = get_data(stats_sql, {'org': current_org}).iloc[0]
    except: s = {}

    # MULTI-TENANCY: Loan categories should ideally be org-independent but can be restricted if needed
    df_sub = get_data("SELECT DISTINCT mapped_category, account_type_category FROM app.loans l JOIN app.customers c ON l.pan = c.pan WHERE c.org_id = :org ORDER BY 1,2", {'org': current_org})
    sub_map = df_sub.groupby('mapped_category')['account_type_category'].apply(list).to_dict()

    prods = [
        ("Personal_Loans","Personal Loan", "pl"), ("Home_Loans","Home Loan", "hl"), ("Auto_Loans","Auto Loan", "auto"),
        ("Business_Loans","Biz Loan", "bl"), ("Gold_Loans","Gold Loan", "gl"), ("Credit_Cards","Credit Cards", "cc")
    ]
    
    curr_filt, curr_sub = {}, {}
    rows = [st.columns(3), st.columns(3)]
    current_reset = st.session_state.get('reset_trigger', 0)
    
    for col, (dk, lbl, code) in zip(rows[0]+rows[1], prods):
        with col:
            render_unified_filter_card(lbl, s, code)
            av = sub_map.get(dk, [])
            if av:
                saved = st.session_state['camp_subcats'].get(dk, [])
                curr_sub[dk] = st.multiselect("Types", av, default=saved, key=f"s_{dk}_{current_reset}", placeholder="Sub-Types", label_visibility="collapsed")
            else: curr_sub[dk] = []
            
            st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)
            defs = st.session_state['camp_filters'].get(dk, [])
            chk_c1, chk_c2, chk_c3 = st.columns(3)
            sel = []
            if chk_c1.checkbox("Active", "Active" in defs, key=f"c_{dk}a_{current_reset}"): sel.append("Active")
            if chk_c2.checkbox("Closed", "Closed" in defs, key=f"c_{dk}c_{current_reset}"): sel.append("Closed") 
            if chk_c3.checkbox("NA", "NA" in defs, key=f"c_{dk}n_{current_reset}"): sel.append("NA")
            if sel: curr_filt[dk] = sel
            st.markdown('</div>', unsafe_allow_html=True)

    # 6. Query Execution (With Org ID Isolation)
    if st.button("🚀 Apply Filters & Count", type="primary", use_container_width=True) or st.session_state['auto_run']:
        st.session_state['auto_run'] = False 
        new_demo = {'age': sel_age, 'cibil': sel_score, 'state': sel_state, 'city': sel_city, 'zone': sel_zone}
        st.session_state['camp_demo'] = new_demo
        
        demo_clauses = []
        def fmt_list(lst): return "','".join([str(x).replace("'", "''") for x in lst])
        if new_demo.get('age'): demo_clauses.append(f"c.age_band IN ('{fmt_list(new_demo['age'])}')")
        if new_demo.get('cibil'): demo_clauses.append(f"c.cibil_band IN ('{fmt_list(new_demo['cibil'])}')")
        if new_demo.get('state'): demo_clauses.append(f"c.state_mapped IN ('{fmt_list(new_demo['state'])}')")
        if new_demo.get('city'): demo_clauses.append(f"c.city IN ('{fmt_list(new_demo['city'])}')")
        if new_demo.get('zone'): demo_clauses.append(f"c.zone_mapped IN ('{fmt_list(new_demo['zone'])}')")
            
        # MULTI-TENANCY: The core filter
        demo_clauses.append(f"c.org_id = {current_org}")
        demo_sql = " AND ".join(demo_clauses)

        h_cl = [] 
        ex_cond = [] 
        for c, sts in curr_filt.items():
            sbs = curr_sub.get(c, [])
            ss = [x.replace("'","''") for x in sbs] if sbs else []
            s_sql = f"AND account_type_category IN ('"+"','".join(ss)+"')" if ss else "AND 1=0"
            cat_conditions = []
            for o in sts:
                if o == 'Active':
                    cat_conditions.append(f"COUNT(CASE WHEN mapped_category='{c}' AND active_status='Active' {s_sql} THEN 1 END) > 0")
                    ex_cond.append(f"('{c}','Active')")
                elif o == 'Closed':
                    cat_conditions.append(f"(COUNT(CASE WHEN mapped_category='{c}' AND active_status='Inactive' {s_sql} THEN 1 END) > 0 AND COUNT(CASE WHEN mapped_category='{c}' AND active_status='Active' THEN 1 END) = 0)")
                    ex_cond.append(f"('{c}','Inactive')")
                elif o == 'NA':
                    cat_conditions.append(f"COUNT(CASE WHEN mapped_category='{c}' THEN 1 END) = 0")
            if cat_conditions:
                h_cl.append(f"({' OR '.join(cat_conditions)})")

        h_sql = " AND ".join(h_cl) if h_cl else "1=1"
        
        target_pan_sql = f"""
            SELECT l.pan 
            FROM app.loans l 
            JOIN app.customers c ON l.pan = c.pan 
            WHERE {demo_sql} 
            GROUP BY l.pan 
            HAVING {h_sql}
        """
        cnt_sql = f"SELECT count(*) FROM ({target_pan_sql}) as sub"

        try: cnt = get_data(cnt_sql).iloc[0,0]
        except: cnt = 0
        
        st.session_state.update({
            'audience_count': cnt, 
            'target_sql': target_pan_sql, 
            'export_conds': ex_cond, 
            'camp_filters': curr_filt, 
            'camp_subcats': curr_sub
        })
        st.rerun()

    # 7. Export Section (Multi-tenant restricted download)
    if has_filters and st.session_state['audience_count'] > 0:
        st.markdown("---")
        c_s, c_d = st.columns([1, 1])
        
        with c_s:
            st.subheader("💾 Save Preset")
            with st.form("sv"):
                n = st.text_input("Campaign Name", value=st.session_state.get('loaded_name', ''))
                m = st.text_area("Msg", value=st.session_state.get('camp_msg', ''), height=80)
                is_loaded = st.session_state.get('loaded_id') is not None
                c_btn1, c_btn2 = st.columns(2)
                
                if is_loaded:
                    btn_upd = c_btn1.form_submit_button("🔄 Update Existing")
                    btn_new = c_btn2.form_submit_button("➕ Save as New")
                else:
                    btn_upd = False
                    btn_new = c_btn1.form_submit_button("💾 Save Campaign")

                if btn_upd or btn_new:
                    action = "UPDATE" if btn_upd else "SAVE"
                    pid = st.session_state['loaded_id'] if btn_upd else None
                    manage_campaign(action, name=n, cid="ID", msg=m, filters=curr_filt, sub_cats=curr_sub, demo_filters=st.session_state['camp_demo'], cols=st.session_state.get('camp_cols',[]), pid=pid)
        
        with c_d:
            st.subheader("🚀 Download Data")
            # MULTI-TENANCY: Columns are shared but content is isolated
            opt_sql = "SELECT * FROM app.customers LIMIT 0" if st.session_state['data_level'] == "Customer Level" else "SELECT * FROM app.loans LIMIT 0"
            opt = [c for c in get_data(opt_sql).columns if c not in ['pan','mobile','customer_name']]
            
            dc = st.session_state['camp_cols'] or []
            current_reset = st.session_state.get('reset_trigger', 0)
            sc = st.multiselect("Select Columns", opt, default=[x for x in dc if x in opt], key=f"col_sel_{current_reset}")
            st.session_state['camp_cols'] = sc 
            
            if st.button("Generate Excel", type="primary"):
                with st.spinner("Processing..."):
                    target_sql = st.session_state['target_sql']
                    conds = st.session_state['export_conds']
                    
                    if st.session_state['data_level'] == "Customer Level":
                        cols_to_fetch = ['pan', 'mobile', 'customer_name'] + sc
                        col_str = ", ".join([f"c.{c}" for c in cols_to_fetch])
                        query = f"SELECT {col_str} FROM app.customers c JOIN ({target_sql}) t ON c.pan=t.pan"
                    else:
                        cols_to_fetch = ['pan', 'mobile', 'customer_name'] + sc
                        col_str = ", ".join([f"l.{c}" for c in cols_to_fetch])
                        
                        if not conds: 
                            query = f"SELECT {col_str} FROM app.loans l JOIN ({target_sql}) t ON l.pan=t.pan"
                        else:
                            row_filters = []
                            for cat, status in [eval(x) for x in conds]:
                                sbs = curr_sub.get(cat, [])
                                ss_safe = [x.replace("'","''") for x in sbs] if sbs else []
                                sub_cat_sql = f"AND l.account_type_category IN ('"+"','".join(ss_safe)+"')" if ss_safe else ""
                                row_filters.append(f"(l.mapped_category = '{cat}' AND l.active_status = '{status}' {sub_cat_sql})")
                            where_clause = " OR ".join(row_filters)
                            query = f"SELECT {col_str} FROM app.loans l JOIN ({target_sql}) t ON l.pan = t.pan WHERE {where_clause}"
                    
                    df_exp = get_data(query)
                    b = io.BytesIO()
                    with pd.ExcelWriter(b, engine='xlsxwriter') as w: df_exp.to_excel(w, index=False)
                    log_activity("DOWNLOAD_EXCEL", f"Level: {st.session_state['data_level']} | Count: {len(df_exp)}")
                    st.download_button("Download .xlsx", b.getvalue(), "Campaign_Data.xlsx")