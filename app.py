# import streamlit as st
# import pandas as pd
# import plotly.express as px
# import plotly.graph_objects as go
#
# # --- PAGE CONFIG ---
# st.set_page_config(
#     page_title="Department Payroll & Audit Demo",
#     page_icon="📊",
#     layout="wide"
# )
#
# # --- CONSTANTS & PAYROLL SCHEMA ---
# NUMERIC_COLS = [
#     'Pay', 'Level', 'CGIS-A', 'CGIS-B', 'CGIS-C', 'CGIS-D',
#     'NPST-I', 'UPS-I', 'P-TAX-ASSA', 'GPF-SUBS', 'PF-SUBS',
#     'VOL-GPF', 'HRA', 'HRENT', 'ELEC', 'WATER', 'RLA(D)'
# ]
#
# DEDUCTION_COLS = [
#     'CGIS-A', 'CGIS-B', 'CGIS-C', 'CGIS-D', 'NPST-I', 'UPS-I',
#     'P-TAX-ASSA', 'GPF-SUBS', 'PF-SUBS', 'VOL-GPF', 'HRENT',
#     'ELEC', 'WATER', 'RLA(D)'
# ]
#
# # Standard 7th CPC Level-6 Pay Matrix cells
# LEVEL_6_CELLS = {
#     35400, 36500, 37600, 38700, 39900, 41100, 42300, 43600, 44900,
#     46200, 47600, 49000, 50500, 52000, 53600, 55200, 56900, 58600
# }
#
#
# def run_payroll_audit(df: pd.DataFrame, expected_hra: float, min_pf: float) -> pd.DataFrame:
#     """Clean numeric columns, compute Gross/Net Pay, and evaluate audit rules."""
#     data = df.copy()
#
#     for col in NUMERIC_COLS:
#         if col not in data.columns:
#             data[col] = 0.0
#         data[col] = pd.to_numeric(data[col], errors='coerce').fillna(0.0)
#
#     # Core Payroll Calculations
#     data['Gross_Pay'] = data['Pay'] + data['HRA']
#     data['Total_Deductions'] = data[DEDUCTION_COLS].sum(axis=1)
#     data['Net_Pay'] = data['Gross_Pay'] - data['Total_Deductions']
#     data['HRA_Pct'] = (data['HRA'] / data['Pay'].replace(0, pd.NA)) * 100
#     data['PF_Pct'] = (data['PF-SUBS'] / data['Pay'].replace(0, pd.NA)) * 100
#
#     # Discrepancy Rules
#     remarks_list = []
#     for _, row in data.iterrows():
#         issues = []
#
#         # Rule 1: Net Pay Validity
#         if row['Net_Pay'] <= 0:
#             issues.append("CRITICAL: Net Pay is zero or negative")
#
#         # Rule 2: 7th CPC Level-6 Matrix Verification
#         if row['Level'] == 6 and int(row['Pay']) not in LEVEL_6_CELLS:
#             issues.append(f"Basic Pay ₹{int(row['Pay']):,} differs from standard Level-6 cell")
#
#         # Rule 3: HRA Slab Consistency (0.5% tolerance)
#         if pd.notna(row['HRA_Pct']) and abs(row['HRA_Pct'] - expected_hra) > 0.5:
#             issues.append(f"HRA is {row['HRA_Pct']:.2f}% (Expected ~{expected_hra:.0f}%)")
#
#         # Rule 4: Minimum PF Subscription Threshold
#         if pd.notna(row['PF_Pct']) and row['PF_Pct'] < (min_pf - 0.1):
#             issues.append(f"PF-SUBS is {row['PF_Pct']:.2f}% (Below {min_pf:.0f}% floor)")
#
#         # Rule 5: Mutually Exclusive Pension Check
#         if row['GPF-SUBS'] > 0 and (row['NPST-I'] > 0 or row['UPS-I'] > 0):
#             issues.append("Conflict: Simultaneous GPF and NPS/UPS deductions")
#
#         # Rule 6: Duplicate Employee ID
#         if 'EMP NO' in data.columns and (data['EMP NO'] == row['EMP NO']).sum() > 1:
#             issues.append("Duplicate EMP NO found")
#
#         remarks_list.append(" | ".join(issues) if issues else "Verified")
#
#     data['Status'] = ["Flagged" if r != "Verified" else "OK" for r in remarks_list]
#     data['Audit_Remarks'] = remarks_list
#     return data
#
#
# # --- SIDEBAR CONTROLS ---
# with st.sidebar:
#     st.header("1. Upload Salary File")
#     uploaded_file = st.file_uploader("Upload Payroll CSV", type=["csv"])
#
#     st.header("2. Audit Parameters")
#     expected_hra = st.selectbox("Station HRA Rate (%)", [10.0, 20.0, 24.0, 27.0, 30.0], index=1)
#     min_pf = st.slider("Minimum PF Rate (%)", 0.0, 15.0, 10.0, step=0.5)
#
#     st.header("3. Table View Filter")
#     view_mode = st.radio("Filter Records", ["All Employees", "Flagged Only", "Verified Only"])
#
#
# # --- MAIN DASHBOARD ---
# st.title("📊 Department Salary & Discrepancy Checker")
# st.caption("Upload an external payroll CSV to verify net disbursements, flag slab variances, and inspect payslips.")
#
# if uploaded_file is not None:
#     try:
#         raw_df = pd.read_csv(uploaded_file)
#     except Exception as e:
#         st.error(f"Could not read CSV file: {e}")
#         st.stop()
#
#     df = run_payroll_audit(raw_df, expected_hra, min_pf)
#
#     # Filter dataframe for table display
#     display_df = df.copy()
#     if view_mode == "Flagged Only":
#         display_df = display_df[display_df['Status'] == "Flagged"]
#     elif view_mode == "Verified Only":
#         display_df = display_df[display_df['Status'] == "OK"]
#
#     # --- KPI METRICS ---
#     m1, m2, m3, m4, m5 = st.columns(5)
#     m1.metric("Total Staff", len(df))
#     m2.metric("Total Gross Pay", f"₹{df['Gross_Pay'].sum():,.0f}")
#     m3.metric("Total Deductions", f"₹{df['Total_Deductions'].sum():,.0f}")
#     m4.metric("Net Payable", f"₹{df['Net_Pay'].sum():,.0f}")
#     flagged_count = int((df['Status'] == "Flagged").sum())
#     m5.metric("Discrepancies", flagged_count, delta=f"{flagged_count} flagged" if flagged_count else "0 issues", delta_color="inverse")
#
#     st.divider()
#
#     # --- VISUALIZATIONS ---
#     chart_col1, chart_col2 = st.columns(2)
#
#     with chart_col1:
#         st.subheader("Payroll Distribution (Donut Chart)")
#         ded_breakdown = {col: df[col].sum() for col in DEDUCTION_COLS if df[col].sum() > 0}
#         labels = ["Net Take-Home Pay"] + list(ded_breakdown.keys())
#         values = [df['Net_Pay'].sum()] + list(ded_breakdown.values())
#
#         fig_donut = px.pie(
#             names=labels,
#             values=values,
#             hole=0.45,
#             color_discrete_sequence=px.colors.qualitative.Set2
#         )
#         fig_donut.update_traces(textposition='inside', textinfo='percent+label')
#         fig_donut.update_layout(margin=dict(t=20, b=20, l=10, r=10))
#         st.plotly_chart(fig_donut, use_container_width=True)
#
#     with chart_col2:
#         st.subheader("Employee-Wise Salary Composition")
#         emp_labels = df['NAME'].astype(str) if 'NAME' in df.columns else df.index.astype(str)
#         fig_bar = go.Figure(data=[
#             go.Bar(name='Net Pay', x=emp_labels, y=df['Net_Pay'], marker_color='#2E86AB'),
#             go.Bar(name='PF-SUBS', x=emp_labels, y=df['PF-SUBS'], marker_color='#F18F01'),
#             go.Bar(name='Other Deductions', x=emp_labels, y=df['Total_Deductions'] - df['PF-SUBS'], marker_color='#C73E1D')
#         ])
#         fig_bar.update_layout(
#             barmode='stack',
#             yaxis_title="Amount (₹)",
#             xaxis_title="Employee",
#             margin=dict(t=20, b=20, l=10, r=10)
#         )
#         st.plotly_chart(fig_bar, use_container_width=True)
#
#     # --- PROMINENT DISCREPANCY ALERT BOX ---
#     st.subheader("📋 Payroll Verification & Discrepancy Table")
#     flagged_rows = df[df['Status'] == "Flagged"]
#     if not flagged_rows.empty:
#         with st.expander(f"⚠️ View {len(flagged_rows)} Flagged Discrepancy Details", expanded=True):
#             for _, r in flagged_rows.iterrows():
#                 emp_name = r.get('NAME', 'Unknown')
#                 emp_id = r.get('EMP NO', 'N/A')
#                 st.error(f"**{emp_name} (`{emp_id}`):** {r['Audit_Remarks']}")
#
#     # --- AUDIT TABLE ---
#     cols_to_show = [
#         c for c in [
#             'EMP NO', 'NAME', 'STATION', 'DEPT', 'Desg', 'Level',
#             'Pay', 'HRA', 'HRA_Pct', 'Gross_Pay', 'PF-SUBS', 'PF_Pct',
#             'Total_Deductions', 'Net_Pay', 'Status', 'Audit_Remarks'
#         ] if c in display_df.columns
#     ]
#
#     st.dataframe(
#         display_df[cols_to_show].style.format({
#             'Pay': '₹{:,.0f}',
#             'HRA': '₹{:,.0f}',
#             'Gross_Pay': '₹{:,.0f}',
#             'PF-SUBS': '₹{:,.0f}',
#             'Total_Deductions': '₹{:,.0f}',
#             'Net_Pay': '₹{:,.0f}',
#             'HRA_Pct': '{:.2f}%',
#             'PF_Pct': '{:.2f}%'
#         }),
#         use_container_width=True
#     )
#
#     st.download_button(
#         label="⬇️ Export Audited Report (CSV)",
#         data=df.to_csv(index=False).encode('utf-8'),
#         file_name="audited_salary_report.csv",
#         mime="text/csv"
#     )
#
#     # --- INDIVIDUAL PAYSLIP INSPECTOR ---
#     st.divider()
#     st.subheader("🧾 Quick Employee Payslip Lookup")
#     if 'NAME' in df.columns and 'EMP NO' in df.columns:
#         emp_options = df['NAME'].astype(str) + " — " + df['EMP NO'].astype(str)
#         selected = st.selectbox("Select Employee", emp_options)
#         emp = df[emp_options == selected].iloc[0]
#
#         c1, c2, c3 = st.columns(3)
#         with c1:
#             st.markdown(f"**EMP NO:** `{emp['EMP NO']}`")
#             st.markdown(f"**Designation:** {emp.get('Desg', 'N/A')} (Level {int(emp['Level'])})")
#             st.markdown(f"**Station / Dept:** {emp.get('STATION', 'N/A')} / {emp.get('DEPT', 'N/A')}")
#         with c2:
#             st.markdown("**Earnings**")
#             st.write(f"Basic Pay: ₹{emp['Pay']:,.2f}")
#             st.write(f"HRA ({emp['HRA_Pct']:.2f}%): ₹{emp['HRA']:,.2f}")
#             st.markdown(f"**Gross Pay: ₹{emp['Gross_Pay']:,.2f}**")
#         with c3:
#             st.markdown("**Deductions**")
#             for col in DEDUCTION_COLS:
#                 if emp[col] > 0:
#                     st.write(f"{col}: ₹{emp[col]:,.2f}")
#             st.markdown(f"**Net Pay: ₹{emp['Net_Pay']:,.2f}**")
#
#         if emp['Status'] == "Flagged":
#             st.warning(f"**Audit Alert:** {emp['Audit_Remarks']}")
#         else:
#             st.success("**Status:** Verified — No discrepancies detected.")
#
# else:
#     st.info("👈 Upload `salary_master.csv` from the left sidebar to run the audit and generate charts.")




import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Department Payroll & Audit Demo",
    page_icon="📊",
    layout="wide"
)

# --- CONSTANTS & PAYROLL SCHEMA ---
NUMERIC_COLS = [
    'Pay', 'Level', 'CGIS-A', 'CGIS-B', 'CGIS-C', 'CGIS-D',
    'NPST-I', 'UPS-I', 'P-TAX-ASSA', 'GPF-SUBS', 'PF-SUBS',
    'VOL-GPF', 'HRA', 'HRENT', 'ELEC', 'WATER', 'RLA(D)'
]

DEDUCTION_COLS = [
    'CGIS-A', 'CGIS-B', 'CGIS-C', 'CGIS-D', 'NPST-I', 'UPS-I',
    'P-TAX-ASSA', 'GPF-SUBS', 'PF-SUBS', 'VOL-GPF', 'HRENT',
    'ELEC', 'WATER', 'RLA(D)'
]

# Standard 7th CPC Level-6 Pay Matrix cells
LEVEL_6_CELLS = {
    35400, 36500, 37600, 38700, 39900, 41100, 42300, 43600, 44900,
    46200, 47600, 49000, 50500, 52000, 53600, 55200, 56900, 58600
}


def get_sample_data() -> pd.DataFrame:
    """Synthetic demo records matching the department CSV schema (zero real PII)."""
    return pd.DataFrame([
        {
            'EMP NO': 10000000001, 'NAME': 'SAMPLE STAFF A', 'Bill Unit': '0513-009/NG STAFF',
            'STATION': 'PMY', 'DEPT': 'ENT', 'Desg': 'SR.ACCOUNTANT',
            'DOB': '21-03-1980', 'DOA': '25-06-2000', 'DOR': '31-03-2040',
            'Pay': 41200, 'Level': 6, 'CGIS-C': 30, 'P-TAX-ASSA': 208,
            'PF-SUBS': 3425, 'HRA': 8221, 'RLA(D)': 480
        },
        {
            'EMP NO': 10000000002, 'NAME': 'SAMPLE STAFF B', 'Bill Unit': '0541-006/NG STAFF',
            'STATION': 'PMY', 'DEPT': 'ENT', 'Desg': 'SR.ACCOUNTANT',
            'DOB': '01-01-1968', 'DOA': '27-07-1990', 'DOR': '31-12-2027',
            'Pay': 50410, 'Level': 6, 'CGIS-C': 30, 'P-TAX-ASSA': 208,
            'PF-SUBS': 5033, 'HRA': 12081, 'RLA(D)': 480
        },
        {
            'EMP NO': 10000000003, 'NAME': 'SAMPLE STAFF C', 'Bill Unit': '0541-006/NG STAFF',
            'STATION': 'PMY', 'DEPT': 'ENT', 'Desg': 'ACCOUNTANT',
            'DOB': '15-08-1985', 'DOA': '10-02-2010', 'DOR': '31-08-2045',
            'Pay': 42300, 'Level': 6, 'CGIS-C': 30, 'P-TAX-ASSA': 208,
            'PF-SUBS': 4230, 'HRA': 8460, 'RLA(D)': 480
        }
    ])


def run_payroll_audit(df: pd.DataFrame, expected_hra: float, min_pf: float) -> pd.DataFrame:
    """Clean numeric columns, compute Gross/Net Pay, and evaluate audit rules."""
    data = df.copy()

    for col in NUMERIC_COLS:
        if col not in data.columns:
            data[col] = 0.0
        data[col] = pd.to_numeric(data[col], errors='coerce').fillna(0.0)

    # Core Payroll Calculations
    data['Gross_Pay'] = data['Pay'] + data['HRA']
    data['Total_Deductions'] = data[DEDUCTION_COLS].sum(axis=1)
    data['Net_Pay'] = data['Gross_Pay'] - data['Total_Deductions']
    data['HRA_Pct'] = (data['HRA'] / data['Pay'].replace(0, pd.NA)) * 100
    data['PF_Pct'] = (data['PF-SUBS'] / data['Pay'].replace(0, pd.NA)) * 100

    # Discrepancy Rules
    remarks_list = []
    for _, row in data.iterrows():
        issues = []

        if row['Net_Pay'] <= 0:
            issues.append("CRITICAL: Net Pay is zero or negative")

        if row['Level'] == 6 and int(row['Pay']) not in LEVEL_6_CELLS:
            issues.append(f"Basic Pay ₹{int(row['Pay']):,} differs from standard Level-6 cell")

        if pd.notna(row['HRA_Pct']) and abs(row['HRA_Pct'] - expected_hra) > 0.5:
            issues.append(f"HRA is {row['HRA_Pct']:.2f}% (Expected ~{expected_hra:.0f}%)")

        if pd.notna(row['PF_Pct']) and row['PF_Pct'] < (min_pf - 0.1):
            issues.append(f"PF-SUBS is {row['PF_Pct']:.2f}% (Below {min_pf:.0f}% floor)")

        if row['GPF-SUBS'] > 0 and (row['NPST-I'] > 0 or row['UPS-I'] > 0):
            issues.append("Conflict: Simultaneous GPF and NPS/UPS deductions")

        if 'EMP NO' in data.columns and (data['EMP NO'] == row['EMP NO']).sum() > 1:
            issues.append("Duplicate EMP NO found")

        remarks_list.append(" | ".join(issues) if issues else "Verified")

    data['Status'] = ["Flagged" if r != "Verified" else "OK" for r in remarks_list]
    data['Audit_Remarks'] = remarks_list
    return data


# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.header("1. Data Source")
    uploaded_file = st.file_uploader("Upload Payroll CSV", type=["csv"])
    use_demo = st.checkbox("Use Sample Demo Data (No CSV needed)", value=(uploaded_file is None))

    st.header("2. Audit Parameters")
    expected_hra = st.selectbox("Station HRA Rate (%)", [10.0, 20.0, 24.0, 27.0, 30.0], index=1)
    min_pf = st.slider("Minimum PF Rate (%)", 0.0, 15.0, 10.0, step=0.5)

    st.header("3. Table View Filter")
    view_mode = st.radio("Filter Records", ["All Employees", "Flagged Only", "Verified Only"])


# --- MAIN DASHBOARD ---
st.title("📊 Department Salary & Discrepancy Checker")
st.caption("Upload an external payroll CSV or use the built-in sample dataset to verify net disbursements and flag slab variances.")

raw_df = None
if uploaded_file is not None:
    try:
        raw_df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.error(f"Could not read CSV file: {e}")
        st.stop()
elif use_demo:
    raw_df = get_sample_data()
    st.info("ℹ️ Viewing built-in **Sample Demo Data**. Uncheck the box or upload your own CSV in the left sidebar.")

if raw_df is not None:
    df = run_payroll_audit(raw_df, expected_hra, min_pf)

    # Filter dataframe for table display
    display_df = df.copy()
    if view_mode == "Flagged Only":
        display_df = display_df[display_df['Status'] == "Flagged"]
    elif view_mode == "Verified Only":
        display_df = display_df[display_df['Status'] == "OK"]

    # --- KPI METRICS ---
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Total Staff", len(df))
    m2.metric("Total Gross Pay", f"₹{df['Gross_Pay'].sum():,.0f}")
    m3.metric("Total Deductions", f"₹{df['Total_Deductions'].sum():,.0f}")
    m4.metric("Net Payable", f"₹{df['Net_Pay'].sum():,.0f}")
    flagged_count = int((df['Status'] == "Flagged").sum())
    m5.metric("Discrepancies", flagged_count, delta=f"{flagged_count} flagged" if flagged_count else "0 issues", delta_color="inverse")

    st.divider()

    # --- VISUALIZATIONS ---
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Payroll Distribution (Donut Chart)")
        ded_breakdown = {col: df[col].sum() for col in DEDUCTION_COLS if df[col].sum() > 0}
        labels = ["Net Take-Home Pay"] + list(ded_breakdown.keys())
        values = [df['Net_Pay'].sum()] + list(ded_breakdown.values())

        fig_donut = px.pie(
            names=labels,
            values=values,
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        fig_donut.update_traces(textposition='inside', textinfo='percent+label')
        fig_donut.update_layout(margin=dict(t=20, b=20, l=10, r=10))
        st.plotly_chart(fig_donut, use_container_width=True)

    with chart_col2:
        st.subheader("Employee-Wise Salary Composition")
        emp_labels = df['NAME'].astype(str) if 'NAME' in df.columns else df.index.astype(str)
        fig_bar = go.Figure(data=[
            go.Bar(name='Net Pay', x=emp_labels, y=df['Net_Pay'], marker_color='#2E86AB'),
            go.Bar(name='PF-SUBS', x=emp_labels, y=df['PF-SUBS'], marker_color='#F18F01'),
            go.Bar(name='Other Deductions', x=emp_labels, y=df['Total_Deductions'] - df['PF-SUBS'], marker_color='#C73E1D')
        ])
        fig_bar.update_layout(
            barmode='stack',
            yaxis_title="Amount (₹)",
            xaxis_title="Employee",
            margin=dict(t=20, b=20, l=10, r=10)
        )
        st.plotly_chart(fig_bar, use_container_width=True)

    # --- PROMINENT DISCREPANCY ALERT BOX ---
    st.subheader("📋 Payroll Verification & Discrepancy Table")
    flagged_rows = df[df['Status'] == "Flagged"]
    if not flagged_rows.empty:
        with st.expander(f"⚠️ View {len(flagged_rows)} Flagged Discrepancy Details", expanded=True):
            for _, r in flagged_rows.iterrows():
                emp_name = r.get('NAME', 'Unknown')
                emp_id = r.get('EMP NO', 'N/A')
                st.error(f"**{emp_name} (`{emp_id}`):** {r['Audit_Remarks']}")

    # --- AUDIT TABLE ---
    cols_to_show = [
        c for c in [
            'EMP NO', 'NAME', 'STATION', 'DEPT', 'Desg', 'Level',
            'Pay', 'HRA', 'HRA_Pct', 'Gross_Pay', 'PF-SUBS', 'PF_Pct',
            'Total_Deductions', 'Net_Pay', 'Status', 'Audit_Remarks'
        ] if c in display_df.columns
    ]

    st.dataframe(
        display_df[cols_to_show].style.format({
            'Pay': '₹{:,.0f}',
            'HRA': '₹{:,.0f}',
            'Gross_Pay': '₹{:,.0f}',
            'PF-SUBS': '₹{:,.0f}',
            'Total_Deductions': '₹{:,.0f}',
            'Net_Pay': '₹{:,.0f}',
            'HRA_Pct': '{:.2f}%',
            'PF_Pct': '{:.2f}%'
        }),
        use_container_width=True
    )

    st.download_button(
        label="⬇️ Export Audited Report (CSV)",
        data=df.to_csv(index=False).encode('utf-8'),
        file_name="audited_salary_report.csv",
        mime="text/csv"
    )

    # --- INDIVIDUAL PAYSLIP INSPECTOR ---
    st.divider()
    st.subheader("🧾 Quick Employee Payslip Lookup")
    if 'NAME' in df.columns and 'EMP NO' in df.columns:
        emp_options = df['NAME'].astype(str) + " — " + df['EMP NO'].astype(str)
        selected = st.selectbox("Select Employee", emp_options)
        emp = df[emp_options == selected].iloc[0]

        c1, c2, c3 = st.columns(3)
        with c1:
            st.markdown(f"**EMP NO:** `{emp['EMP NO']}`")
            st.markdown(f"**Designation:** {emp.get('Desg', 'N/A')} (Level {int(emp['Level'])})")
            st.markdown(f"**Station / Dept:** {emp.get('STATION', 'N/A')} / {emp.get('DEPT', 'N/A')}")
        with c2:
            st.markdown("**Earnings**")
            st.write(f"Basic Pay: ₹{emp['Pay']:,.2f}")
            st.write(f"HRA ({emp['HRA_Pct']:.2f}%): ₹{emp['HRA']:,.2f}")
            st.markdown(f"**Gross Pay: ₹{emp['Gross_Pay']:,.2f}**")
        with c3:
            st.markdown("**Deductions**")
            for col in DEDUCTION_COLS:
                if emp[col] > 0:
                    st.write(f"{col}: ₹{emp[col]:,.2f}")
            st.markdown(f"**Net Pay: ₹{emp['Net_Pay']:,.2f}**")

        if emp['Status'] == "Flagged":
            st.warning(f"**Audit Alert:** {emp['Audit_Remarks']}")
        else:
            st.success("**Status:** Verified — No discrepancies detected.")

else:
    st.info("👈 Upload a CSV or check **Use Sample Demo Data** in the left sidebar.")