import streamlit as st
import pandas as pd

def render_audience_card(count, label):
    st.markdown(f"""
    <div class="audience-box-compact">
        <div class="audience-num-compact">{count:,}</div>
        <div class="audience-lbl-compact">{label}</div>
    </div>
    """, unsafe_allow_html=True)

def render_customer_header(c):
    st.markdown(f"""
    <div class="c360-header">
        <div style="display:flex; justify-content:space-between; align-items:center;">
            <div>
                <div style="font-size:22px; font-weight:800; color:#fff;">{c.get('customer_name', 'Unknown')}</div>
                <div style="font-size:11px; color:#cbd5e1; margin-top:2px; font-family:monospace;">
                    {c['pan']} | 📱 {c.get('mobile', 'N/A')} | 📍 {c.get('city', 'N/A')}
                </div>
            </div>
            <div style="text-align:right; border:1px solid #334155; padding:4px 10px; border-radius:6px; background:#0f172a;">
                <div style="font-size:9px; color:#94a3b8; text-transform:uppercase;">Credit Score</div>
                <div style="font-size:24px; font-weight:800; color:{'#34d399' if c.get('cibil_score',0) > 750 else '#facc15'}; line-height:1;">
                    {c.get('cibil_score', 'N/A')}
                </div>
            </div>
        </div>
        <div style="display:flex; margin-top:15px; border-top:1px solid #334155; padding-top:12px; justify-content: space-around;">
            <div class="c360-stat-box">
                <div style="font-size:9px; color:#94a3b8;">SANCTIONED</div>
                <div style="font-size:14px; font-weight:600; color:#38bdf8;">₹{c.get('total_sanctioned', 0):,.0f}</div>
            </div>
            <div class="c360-stat-box">
                <div style="font-size:9px; color:#94a3b8;">OUTSTANDING</div>
                <div style="font-size:14px; font-weight:600; color:#f87171;">₹{c.get('total_outstanding', 0):,.0f}</div>
            </div>
            <div class="c360-stat-box">
                <div style="font-size:9px; color:#94a3b8;">EMI</div>
                <div style="font-size:14px; font-weight:600; color:#fbbf24;">₹{c.get('total_emi', 0):,.0f}</div>
            </div>
            <div class="c360-stat-box">
                <div style="font-size:9px; color:#94a3b8;">UPDATED</div>
                <div style="font-size:14px; font-weight:600; color:#a855f7;">
                    {pd.to_datetime(c.get('record_date')).strftime('%d %b %Y') if c.get('record_date') else 'N/A'}
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_unified_filter_card(label, s_data, code):
    st.markdown(f"""
        <div class="unified-card">
            <div class="filter-header">
                <span>{label}</span>
            </div>
            <div class="kpi-row">
                <div class="kpi-item"><span class="kpi-val clr-act">{s_data.get(f'{code}_act',0):,}</span><span class="kpi-lbl">Act</span></div>
                <div class="kpi-item"><span class="kpi-val clr-cls">{s_data.get(f'{code}_cls',0):,}</span><span class="kpi-lbl">Cls</span></div>
                <div class="kpi-item"><span class="kpi-val clr-na">{s_data.get(f'{code}_na',0):,}</span><span class="kpi-lbl">NA</span></div>
            </div>
    """, unsafe_allow_html=True)
    # Note: Closing div </div> must be rendered after Streamlit widgets