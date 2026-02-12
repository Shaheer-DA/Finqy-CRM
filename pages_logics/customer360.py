import streamlit as st
import pandas as pd
from modules.database import get_data, log_activity
from modules.utils import parse_payment_history_matrix
from modules.components import render_customer_header

def render_page():
    st.title("👤 Customer 360")
    
    # 1. Search Bar
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        val = st.text_input("Search PAN / Mobile / ID", key="s360", placeholder="Enter Identifier...").strip().upper()
    
    if not val: return

    # 2. Fetch Customer Data (SaaS Hardened)
    try: 
        # MULTI-TENANCY: We add 'AND org_id = :org' to ensure isolation.
        # The 'get_data' function automatically injects the ':org' parameter from the session.
        query = """
            SELECT * FROM app.customers 
            WHERE (pan = :v OR CAST(mobile AS TEXT) = :v) 
            AND org_id = :org 
            LIMIT 1
        """
        df = get_data(query, {'v': val})
    except Exception as e:
        st.error("Database Connection Failed")
        return
    
    if df.empty: 
        st.warning(f"❌ No customer found with identifier: {val}")
        return
    
    c = df.iloc[0]
    uid = c['pan']
    
    # Audit Log: Record that this specific user accessed this specific profile
    log_activity("VIEW_CUSTOMER", f"Viewed 360 profile for {uid}")

    # 3. Header Component
    render_customer_header(c)

    # 4. Product Portfolio Grid
    st.markdown("### 🏦 Product Portfolio")
    
    # Helper to map statuses to SaaS colors
    def get_status_style(status, count):
        if status == 'Active': return "#dcfce7", "#15803d", str(count) if count > 0 else "✓" # Green-100/700
        if status == 'Closed': return "#fff7ed", "#c2410c", "0" # Orange-50/700
        return "#f1f5f9", "#94a3b8", "-" # Slate-100/400

    products = [
        ("Personal", c.get('active_pl_count', 0), c.get('status_pl', 'NA')), 
        ("Home", c.get('active_hl_count', 0), c.get('status_hl', 'NA')), 
        ("Auto", c.get('active_auto_count', 0), c.get('status_auto', 'NA')), 
        ("Business", c.get('active_bl_count', 0), c.get('status_bl', 'NA')), 
        ("Gold", c.get('active_gl_count', 0), c.get('status_gl', 'NA')), 
        ("Edu", c.get('active_el_count', 0), c.get('status_el', 'NA')), 
        ("Credit Card", c.get('active_cc_count', 0), c.get('status_cc', 'NA'))
    ]
    
    cols = st.columns(7)
    for col, (label, count, status) in zip(cols, products):
        with col:
            bg, txt, disp = get_status_style(status, count)
            # Using inline flex for better centering
            st.markdown(f"""
            <div class="modern-card" style="background:{bg}; border:1px solid {bg}; padding:10px; text-align:center; min-height:80px; display:flex; flex-direction:column; justify-content:center; align-items:center;">
                <div style="font-size:18px; font-weight:800; color:{txt}; line-height:1; margin-bottom:4px;">{disp}</div>
                <div style="font-size:10px; font-weight:700; color:{txt}; text-transform:uppercase; letter-spacing:0.5px;">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    # 5. Report Buttons
    st.markdown("###")
    r1, r2, r3, r4 = st.columns(4)
    with r1:
        q_rep = c.get('q_report')
        if q_rep and str(q_rep).startswith('http'):
            st.link_button("📄 Q-Report", q_rep, use_container_width=True)
        else:
            st.button("No Q-Report", disabled=True, use_container_width=True, key=f"q_btn_{uid}")
    with r2:
        f_rep = c.get('full_credit_report')
        if f_rep and str(f_rep).startswith('http'):
            st.link_button("📑 Credit Report", f_rep, use_container_width=True)
        else:
            st.button("No Credit Report", disabled=True, use_container_width=True, key=f"f_btn_{uid}")
    with r3:
        st.button("🔗 CPL Report", disabled=True, use_container_width=True)
    with r4:
        source = c.get('source_db', 'Unknown')
        st.markdown(f"""
            <div style='padding:8px; background:#f8fafc; color:#64748b; text-align:center; 
            font-weight:600; font-size:11px; border-radius:6px; border:1px solid #e2e8f0; margin-top:0px;'>
            SOURCE: {source.upper()}
            </div>
        """, unsafe_allow_html=True)

    st.divider()
    
    # 6. Detail Tabs
    t1, t2, t3 = st.tabs(["💳 Loan History", "📅 Payment Behavior", "🔎 Enquiries"])
    
    # We fetch loans by PAN. Since PAN is unique and we verified the customer belongs to Org, this is safe.
    loans_df = get_data(
        """SELECT mapped_category, bank_name, active_status, sanctioned_amount, current_balance, emi_amount, 
           date_opened, payment_history_string, has_dpd 
           FROM app.loans WHERE pan=:p ORDER BY date_opened DESC""", 
        {'p': uid}
    )

    # --- TAB 1: History ---
    with t1:
        if not loans_df.empty:
            # Clean dataframe for display
            disp_df = loans_df.drop(columns=['payment_history_string', 'has_dpd'])
            st.dataframe(disp_df, use_container_width=True, hide_index=True)
        else: 
            st.info("No loan records found.")

    # --- TAB 2: Payment Matrix ---
    with t2:
        if not loans_df.empty:
            # Legend
            st.markdown("""
            <div style="display:flex; gap:15px; font-size:11px; margin-bottom:15px; justify-content:center; color:#475569; background:#f8fafc; padding:8px; border-radius:8px; border:1px solid #f1f5f9;">
                <span style="display:flex;align-items:center;gap:4px"><div style="width:8px;height:8px;background:#10b981;border-radius:50%"></div>On Time</span> 
                <span style="display:flex;align-items:center;gap:4px"><div style="width:8px;height:8px;background:#eab308;border-radius:50%"></div>1-30 Days</span> 
                <span style="display:flex;align-items:center;gap:4px"><div style="width:8px;height:8px;background:#f97316;border-radius:50%"></div>31-60 Days</span> 
                <span style="display:flex;align-items:center;gap:4px"><div style="width:8px;height:8px;background:#ef4444;border-radius:50%"></div>61-90 Days</span> 
                <span style="display:flex;align-items:center;gap:4px"><div style="width:8px;height:8px;background:#b91c1c;border-radius:50%"></div>90+ Days</span>
            </div>""", unsafe_allow_html=True)
            
            # Filter
            dpd_filter = st.radio("Show Accounts:", ["All Accounts", "Delinquent Only", "Clean Only"], horizontal=True, label_visibility="collapsed")
            
            if dpd_filter == "Delinquent Only": 
                filtered_loans = loans_df[loans_df['has_dpd'].astype(str).str.lower().isin(['yes', 'true', '1'])]
            elif dpd_filter == "Clean Only": 
                filtered_loans = loans_df[~loans_df['has_dpd'].astype(str).str.lower().isin(['yes', 'true', '1'])]
            else: 
                filtered_loans = loans_df

            if filtered_loans.empty:
                st.caption("No accounts match the selected filter.")

            # Render Cards
            for i, row in filtered_loans.iterrows():
                # Use .modern-card class from styles.css
                st.markdown('<div class="modern-card">', unsafe_allow_html=True)
                
                # Compact Header
                c_info, c_stats = st.columns([1.5, 2.5])
                with c_info:
                    st.markdown(f"""
                        <div style='font-weight:800; font-size:14px; color:#0f172a;'>{row['bank_name']}</div>
                        <div style='font-size:11px; color:#64748b; font-weight:500;'>{row['mapped_category']} • {row['active_status']}</div>
                    """, unsafe_allow_html=True)
                with c_stats:
                    st.markdown(f"""
                        <div style='display:flex; justify-content:flex-end; gap:15px; font-size:12px;'>
                            <div style='text-align:right;'><span style='color:#94a3b8; font-size:10px; text-transform:uppercase;'>Balance</span><br><b style='color:#0f172a'>₹{row['current_balance']:,.0f}</b></div>
                            <div style='text-align:right;'><span style='color:#94a3b8; font-size:10px; text-transform:uppercase;'>EMI</span><br><b style='color:#0f172a'>₹{row['emi_amount']:,.0f}</b></div>
                        </div>
                    """, unsafe_allow_html=True)

                # Matrix Calculation
                matrix_data, max_dpd = parse_payment_history_matrix(row['payment_history_string'], row.get('date_opened'))
                years = sorted(matrix_data.keys(), reverse=True)
                
                if years:
                    months = [f"{m:02d}" for m in range(1, 13)]
                    # Use .payment-matrix class from styles.css
                    tbl = f"""<table class="payment-matrix" style="width:100%; margin-top:12px;">
                        <thead><tr><th style='text-align:center;'>Yr</th>{"".join([f'<th>{m}</th>' for m in months])}</tr></thead><tbody>"""
                    
                    for yr in years:
                        tbl += f"<tr><td class='year-cell' style='background:#f1f5f9; color:#475569; font-weight:700;'>{str(yr)[-2:]}</td>"
                        for m_num in range(1, 13):
                            cell = matrix_data[yr].get(m_num, {"val": "", "bg": "transparent"})
                            if cell['val']:
                                # White text for better contrast on colored pills
                                txt_col = "#ffffff" if cell['bg'] not in ["#eab308", "#dcfce7"] else "#0f172a" 
                                content = f"<div class='dpd-pill' style='background:{cell['bg']}; color:{txt_col}; box-shadow:0 1px 2px rgba(0,0,0,0.1);'>{cell['val']}</div>"
                            else:
                                content = "<span style='color:#cbd5e1;'>-</span>"
                            tbl += f"<td>{content}</td>"
                        tbl += "</tr>"
                    st.markdown(tbl + "</tbody></table>", unsafe_allow_html=True)
                else: 
                    st.caption("No payment history string available.")
                
                st.markdown('</div>', unsafe_allow_html=True) # End modern-card

        else: st.info("No payment data available for this customer.")

    # --- TAB 3: Enquiries ---
    with t3:
        enq = get_data("SELECT enquiry_date, lender, amount, purpose FROM app.enquiries WHERE pan=:p ORDER BY enquiry_date DESC", {'p': uid})
        if not enq.empty: 
            st.dataframe(enq, use_container_width=True, hide_index=True)
        else: 
            st.info("No enquiries found.")