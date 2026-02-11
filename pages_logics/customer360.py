import streamlit as st
from modules.database import log_activity

def render_page():
    st.title("👥 Customer 360")
    st.info("Customer 360 module is under construction.")
    
    # Placeholder for customer search
    st.text_input("Search Customer (Name/PAN/Mobile)", placeholder="Search...")
    
    if st.button("Refresh Data"):
        log_activity("REFRESH", "Customer 360 data refresh triggered")
        st.toast("Refreshing...")
