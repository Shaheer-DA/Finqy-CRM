import streamlit as st
import pandas as pd

def render_audience_card(count, label):
    """Renders the primary audience metric using the deep-gradient SaaS style."""
    st.markdown(f"""
    <div class="metric-container">
        <div class="metric-num">{count:,}</div>
        <div class="metric-lbl">{label}</div>
    </div>
    """, unsafe_allow_html=True)

def render_customer_header(c):
    """Renders the modernized Customer 360 header with consistent SaaS typography."""
    cibil_color = "#10b981" if c.get('cibil_score', 0) > 750 else "#f59e0b"
    
    st.markdown(f"""
    <div class="modern-card" style="background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%); border:1px solid #334155;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <div style="font-size:24px; font-weight:800; color:#f8fafc;">{c.get('customer_name', 'Unknown')}</div>
                <div style="font-size:12px; color:#94a3b8; margin-top:5px; font-family:monospace;">
                    <span style="background:#334155; padding:2px 8px; border-radius:4px; color:#e2e8f0;">PAN: {c['pan']}</span> &nbsp;
                    <span style="background:#334155; padding:2px 8px; border-radius:4px; color:#e2e8f0;">📱 {c.get('mobile', 'N/A')}</span> &nbsp;
                    <span style="background:#334155; padding:2px 8px; border-radius:4px; color:#e2e8f0;">📍 {c.get('city', 'N/A')}</span>
                </div>
            </div>
            <div style="text-align:right;">
                <div style="font-size:10px; color:#94a3b8; text-transform:uppercase; letter-spacing:1px;">Credit Score</div>
                <div style="font-size:32px; font-weight:800; color:{cibil_color}; line-height:1;">
                    {c.get('cibil_score', 'N/A')}
                </div>
            </div>
        </div>
        <div style="display:flex; gap:30px; margin-top:20px; border-top:1px solid #334155; padding-top:15px;">
            <div class="kpi-item" style="text-align:left;">
                <div class="kpi-lbl">Sanctioned</div>
                <div class="kpi-val" style="color:#38bdf8;">₹{c.get('total_sanctioned', 0):,.0f}</div>
            </div>
            <div class="kpi-item" style="text-align:left;">
                <div class="kpi-lbl">Outstanding</div>
                <div class="kpi-val" style="color:#ef4444;">₹{c.get('total_outstanding', 0):,.0f}</div>
            </div>
            <div class="kpi-item" style="text-align:left;">
                <div class="kpi-lbl">Estimated EMI</div>
                <div class="kpi-val" style="color:#f59e0b;">₹{c.get('total_emi', 0):,.0f}</div>
            </div>
            <div class="kpi-item" style="text-align:left;">
                <div class="kpi-lbl">Updated</div>
                <div class="kpi-val" style="color:#a855f7;">
                    {pd.to_datetime(c.get('record_date')).strftime('%d %b %Y') if c.get('record_date') else 'N/A'}
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_unified_filter_card(label, stats, code):
    """Renders a product filter card using the modern-card and kpi-row classes."""
    st.markdown(f"""
        <div class="modern-card">
            <div class="card-header">
                <span>{label}</span>
            </div>
            <div class="kpi-row">
                <div class="kpi-item">
                    <span class="kpi-val clr-act">{stats.get(f'{code}_act', 0):,}</span>
                    <span class="kpi-lbl">Active</span>
                </div>
                <div class="kpi-item">
                    <span class="kpi-val clr-cls">{stats.get(f'{code}_cls', 0):,}</span>
                    <span class="kpi-lbl">Closed</span>
                </div>
                <div class="kpi-item">
                    <span class="kpi-val clr-na">{stats.get(f'{code}_na', 0):,}</span>
                    <span class="kpi-lbl">NA</span>
                </div>
            </div>
    """, unsafe_allow_html=True)
    # Note: The closing </div> for .modern-card must be handled in the parent 
    # logic after rendering specific Streamlit widgets (checkboxes/selects).

def render_status_pill(value, color_class="clr-na"):
    """Renders a small status pill for tables or lists."""
    st.markdown(f"""
        <span class="dpd-pill {color_class}">{value}</span>
    """, unsafe_allow_html=True)