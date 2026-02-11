import pandas as pd
import ast
import re
import datetime

def parse_payment_history_matrix(history_raw, record_date=None):
    """Parses history string into a year-month matrix with colors."""
    if not history_raw or pd.isna(history_raw): return {}, 0
    
    history_items = []
    # Logic 1: JSON List
    if str(history_raw).strip().startswith("["):
        try:
            data = ast.literal_eval(str(history_raw))
            for item in data:
                history_items.append((item.get('key', ''), str(item.get('PaymentStatus', ''))))
        except: pass
    # Logic 2: CSV String
    else:
        raw_list = [s.strip() for s in str(history_raw).split(',')]
        current_dt = (pd.to_datetime(record_date) if record_date else datetime.datetime.now()) + pd.DateOffset(months=1)
        for i, stat in enumerate(raw_list):
            dt = current_dt - pd.DateOffset(months=i) # Backwards from now
            history_items.append((dt.strftime("%b-%y"), str(stat)))

    cibil_map = {
        "STD": "000", "CUR": "000", "CURRENT": "000", "OK": "000", "NEW": "NEW", "CLSD": "CLSD",
        "SMA": "030", "SMA0": "030", "SMA1": "060", "SMA2": "090",
        "SUB": "900", "DBT": "900", "LSS": "900", "WRO": "900", "SET": "SET"
    }

    matrix = {}
    max_dpd = 0
    
    for lbl, status in history_items:
        try:
            # Parse Date
            if '-' in lbl and len(lbl.split('-')) == 2:
                parts = lbl.split('-')
                dt = pd.to_datetime(lbl, format='%b-%y')
                yr, m_num = dt.year, dt.month
            else: continue

            status_upper = status.upper().strip()
            display_val = ""
            bg = "transparent"
            dpd = 0
            
            # Logic: Numeric vs Keyword
            nums = re.findall(r"\d+", status_upper)
            if nums:
                dpd = int(nums[0])
                if dpd > 0:
                    display_val = str(dpd)
                    max_dpd = max(max_dpd, dpd)
            elif any(k in status_upper for k in cibil_map):
                key = next(k for k in cibil_map if k in status_upper)
                val_mapped = cibil_map[key]
                if val_mapped == "900": dpd = 900; display_val = "900"
                elif "SMA" in key: dpd = int(val_mapped); display_val = val_mapped
                max_dpd = max(max_dpd, dpd)
            elif status_upper in ["SET", "WRO"]:
                dpd = 900; display_val = status_upper
                max_dpd = 900

            # Colors
            if dpd >= 90: bg = "#b91c1c" # Dark Red
            elif dpd > 60: bg = "#ef4444" # Red
            elif dpd > 30: bg = "#f97316" # Orange
            elif dpd > 0: bg = "#eab308" # Yellow
            
            if yr not in matrix: matrix[yr] = {}
            matrix[yr][m_num] = {"val": display_val, "bg": bg}
        except: continue
        
    return matrix, max_dpd