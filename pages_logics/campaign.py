import streamlit as st
import json
import pandas as pd
from modules.database import get_data, execute_sql, log_activity
from modules.components import render_audience_card

# --- Constants for Dropdowns ---
CITIES = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad", "Pune"]
LOAN_TYPES = ["Personal Loan", "Home Loan", "Business Loan", "Credit Card", "Loan Against Property"]
BANKS = ["HDFC", "ICICI", "SBI", "Axis", "Kotak"]

def manage_campaign(action, name=None, cid=None, msg=None, filters=None, cols=None, sub_cats=None, pid=None, demo_filters=None):
    data = {'main_filters': filters, 'sub_categories': sub_cats, 'demo_filters': demo_filters or {}}
    try:
        if action == "SAVE":
            if not name or not cid:
                st.warning("Campaign Name and ID are required!")
                return
            execute_sql("INSERT INTO app.campaign_presets (campaign_name, campaign_id, template_message, selected_filters, selected_columns) VALUES (:n, :c, :m, :f, :cols)",
                        {'n':name, 'c':cid, 'm':msg, 'f':json.dumps(data), 'cols':json.dumps(cols)})
            st.toast("Campaign Preset Saved!", icon="💾")
            log_activity("CAMPAIGN_SAVE", f"Saved campaign: {name}")
            
        elif action == "UPDATE":
            if not pid: return
            execute_sql("UPDATE app.campaign_presets SET campaign_name=:n, template_message=:m, selected_filters=:f, selected_columns=:cols WHERE id=:id",
                        {'n':name, 'm':msg, 'f':json.dumps(data), 'cols':json.dumps(cols), 'id':pid})
            st.toast("Campaign Updated!", icon="✅")
            log_activity("CAMPAIGN_UPDATE", f"Updated campaign: {name}")
            
        elif action == "DELETE":
            if not pid: return
            execute_sql("DELETE FROM app.campaign_presets WHERE id=:id", {'id':pid})
            st.toast("Campaign Deleted!", icon="🗑️")
            log_activity("CAMPAIGN_DELETE", f"Deleted campaign id: {pid}")
            st.rerun()
            
    except Exception as e: 
        st.error(f"Database Error: {e}")

def render_page():
    st.title("📊 Campaign Extractor")
    st.markdown("Create and manage marketing campaigns by filtering customer segments.")
    
    # --- Sidebar: Presets & Config ---
    with st.sidebar:
        st.header("📂 Presets")
        presets = get_data("SELECT id, campaign_name FROM app.campaign_presets ORDER BY id DESC")
        
        selected_preset_id = st.selectbox("Load Preset", [None] + presets['id'].tolist(), format_func=lambda x: next((r['campaign_name'] for i, r in presets.iterrows() if r['id'] == x), "New Campaign"))
        
        preset_data = {}
        if selected_preset_id:
            raw_data = get_data("SELECT * FROM app.campaign_presets WHERE id = :id", {'id': selected_preset_id})
            if not raw_data.empty:
                preset_data = raw_data.iloc[0].to_dict()
                filters_json = json.loads(preset_data.get('selected_filters', '{}'))
                preset_data['main_filters'] = filters_json.get('main_filters', {})
                preset_data['sub_categories'] = filters_json.get('sub_categories', [])
                preset_data['demo_filters'] = filters_json.get('demo_filters', {})
                preset_data['selected_columns'] = json.loads(preset_data.get('selected_columns', '[]'))

    # --- Main Input Form ---
    with st.container():
        c1, c2, c3 = st.columns([1, 1, 2])
        c_name = c1.text_input("Campaign Name", value=preset_data.get('campaign_name', ''))
        c_id = c2.text_input("Campaign ID", value=preset_data.get('campaign_id', ''))
        c_msg = c3.text_area("Template Message", value=preset_data.get('template_message', ''), height=100)

    st.divider()

    # --- Filters Section (Expandable) ---
    st.subheader("🔍 Audience Segmentation")
    
    with st.expander("🌍 Demographic Filters", expanded=True):
        d1, d2, d3 = st.columns(3)
        sel_cities = d1.multiselect("Cities", CITIES, default=preset_data.get('demo_filters', {}).get('cities', []))
        min_age = d2.number_input("Min Age", 18, 100, preset_data.get('demo_filters', {}).get('min_age', 18))
        max_age = d3.number_input("Max Age", 18, 100, preset_data.get('demo_filters', {}).get('max_age', 65))
        
    with st.expander("💰 Financial & Product Filters", expanded=True):
        f1, f2, f3 = st.columns(3)
        sel_loans = f1.multiselect("Loan Types", LOAN_TYPES, default=preset_data.get('sub_categories', []))
        min_score = f2.slider("Min CIBIL Score", 300, 900, preset_data.get('main_filters', {}).get('min_score', 650))
        max_dpd = f3.slider("Max DPD (Past 3 Months)", 0, 900, preset_data.get('main_filters', {}).get('max_dpd', 0))

    with st.expander("📋 Output Configuration", expanded=False):
        all_cols = ["Customer Name", "Mobile", "City", "Loan Amount", "CIBIL Score", "Email", "PAN", "DOB"]
        sel_cols = st.multiselect("Select Columns to Export", all_cols, default=preset_data.get('selected_columns', all_cols[:4]))

    # --- Action Bar ---
    st.divider()
    b1, b2, b3, b4 = st.columns([1, 1, 1, 3])
    
    if b1.button("💾 Save New", type="primary"):
        manage_campaign("SAVE", name=c_name, cid=c_id, msg=c_msg, 
                        filters={'min_score': min_score, 'max_dpd': max_dpd}, 
                        cols=sel_cols, sub_cats=sel_loans, 
                        demo_filters={'cities': sel_cities, 'min_age': min_age, 'max_age': max_age})
        
    if selected_preset_id and b2.button("Qw Update"):
        manage_campaign("UPDATE", name=c_name, cid=c_id, msg=c_msg, 
                        filters={'min_score': min_score, 'max_dpd': max_dpd}, 
                        cols=sel_cols, sub_cats=sel_loans, 
                        demo_filters={'cities': sel_cities, 'min_age': min_age, 'max_age': max_age},
                        pid=selected_preset_id)
        
    if selected_preset_id and b3.button("🗑️ Delete", type="secondary"):
        manage_campaign("DELETE", pid=selected_preset_id)
        
    if b4.button("🚀 Run Extraction"):
        st.info("Extraction logic initiated... (Backend Integration Pending)")
        render_audience_card(1250, "Estimated Audience") # Mock count
