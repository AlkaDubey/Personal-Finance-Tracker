


# app.py
import time
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.io as pio
import plotly.graph_objects as go
import json
import os
from datetime import datetime
from io import BytesIO



# --------------------
# Compat helper: safe rerun (works across streamlit versions)
# --------------------
def safe_rerun():
    """
    Try to call Streamlit's rerun functions if available. Otherwise toggle a session_state flag
    to force a re-render.
    """
    try:
        if hasattr(st, "experimental_rerun"):
            st.experimental_rerun()
            return
        if hasattr(st, "rerun"):
            st.rerun()
            return
    except Exception:
        pass
    # fallback: toggle a dummy session state value to trigger rerender
    st.session_state["_rerun_toggle"] = not st.session_state.get("_rerun_toggle", False)

# --------------------
DATA_CSV = "expenses.csv"
VAULT_FILE = "vault.json"

st.set_page_config(page_title="Personal Finance Tracker", layout="wide")




# --------------------
# Pastel theme + CSS (dark page)
# --------------------
PALETTE = {
    "bg": "#000000",
    "card": "#0b0c0e",
    "text": "#FFFFFF",
    "muted": "#BFC9CC",
    "accent1": "#7ECAF2",
    "accent2": "#8FE3C6",
    "accent3": "#FFD8A8",
    "button_gradient": "linear-gradient(90deg,#7ECAF2,#8FE3C6)"
}

st.markdown(f"""
<style>
/* Whole app background -> pure black */
[data-testid="stAppViewContainer"], .stApp {{
  background-color: #000000 !important;
  color: #FFFFFF !important;
}}

.block-container {{
  max-width: 1200px !important;
  margin-left: auto !important;
  margin-right: auto !important;
  padding-top: 20px !important;
  padding-bottom: 40px !important;
  padding-left: 24px !important;
  padding-right: 24px !important;
}}

/* Sidebar -> near-black */
[data-testid="stSidebar"] {{
  background-color: #050505 !important;
  color: #FFFFFF !important;
  border-right: 1px solid rgba(255,255,255,0.04) !important;
}}

/* Cards and sections: dark panels for readability */
.block-container .css-1d391kg, .css-1outpf7, .stCard, .stSidebar {{
  background: #0b0c0e !important;
  color: #FFFFFF !important;
  border-radius: 12px !important;
  padding: 10px !important;
  box-shadow: 0 8px 22px rgba(0,0,0,0.6) !important;
}}

h1, h2, h3, h4, h5, h6 {{
  color: #FFFFFF !important;
  font-weight: 700 !important;
}}
body, .stText, .stMarkdown, .stDataFrame, .stTable, .css-1aumxhk, label, p, span {{
  color: #FFFFFF !important;
}}

.stMetricValue, .stMetricLabel {{
  color: #FFFFFF !important;
  font-weight: 800 !important;
}}

.stDataFrame thead tr th {{
  background: #0b0c0e !important;
  color: #FFFFFF !important;
  font-weight: 700 !important;
  border-bottom: 1px solid rgba(255,255,255,0.04) !important;
}}
.stDataFrame tbody td {{
  background: transparent !important;
  color: #FFFFFF !important;
}}

input, textarea, select, .stNumberInput input, .stTextInput input {{
  background: #0b0c0e !important;
  color: #FFFFFF !important;
  border: 1px solid rgba(255,255,255,0.06) !important;
}}

.stButton>button {{
  background: {PALETTE['button_gradient']} !important;
  color: #FFFFFF !important;
  border-radius: 8px !important;
  padding: 6px 10px !important;
  font-weight: 700 !important;
  box-shadow: 0 4px 14px rgba(0,0,0,0.6) !important;
}}

.stSlider label, .stSlider span, .stSlider div {{
  color: #FFFFFF !important;
}}

.stProgress > div > div > div[role="progressbar"] {{
  background: {PALETTE['accent2']} !important;
}}

.js-plotly-plot .plotly .main-svg {{
  background: transparent !important;
}}

::placeholder {{
  color: rgba(255,255,255,0.65) !important;
}}

@media (max-width: 900px) {{
  .block-container {{ padding-left: 12px !important; padding-right:12px !important; }}
}}
</style>
""", unsafe_allow_html=True)

# --------------------
# Plotly template (deep dark)
# --------------------
px_colors = [PALETTE['accent1'], PALETTE['accent2'], PALETTE['accent3'], "#C29FFF", "#FFABAB"]
try:
    base_template = pio.templates["simple_white"]
except Exception:
    base_template = pio.templates[pio.templates.default]
pio.templates["pastel_template"] = base_template

pastel_layout = {
    "paper_bgcolor": "#000000",
    "plot_bgcolor": "#000000",
    "font": {"color": "#FFFFFF", "family": "Segoe UI, Roboto, Arial"},
    "legend": {"bgcolor": "rgba(0,0,0,0)", "bordercolor": "rgba(255,255,255,0.12)", "borderwidth": 1, "font": {"color": "#FFFFFF"}},
    "title": {"font": {"color": "#FFFFFF", "size": 16}},
    "xaxis": {"title": {"font": {"color": "#FFFFFF"}}, "tickfont": {"color": "#FFFFFF"},
              "gridcolor": "rgba(255,255,255,0.06)", "zerolinecolor": "rgba(255,255,255,0.08)", "linecolor": "rgba(255,255,255,0.16)"},
    "yaxis": {"title": {"font": {"color": "#FFFFFF"}}, "tickfont": {"color": "#FFFFFF"},
              "gridcolor": "rgba(255,255,255,0.06)", "zerolinecolor": "rgba(255,255,255,0.08)", "linecolor": "rgba(255,255,255,0.16)"},
    "colorway": px_colors,
}
try:
    pio.templates["pastel_template"].layout.update(pastel_layout)
except Exception:
    try:
        pio.templates["pastel_template"].layout = pastel_layout
    except Exception:
        pio.templates["pastel_template"] = {"layout": pastel_layout}
px.defaults.template = "pastel_template"
px.defaults.color_discrete_sequence = px_colors
pio.templates.default = "pastel_template"

# --------------------
# Helpers & storage
# --------------------
def gradient_card_html(title, value, accent_hex):
    return (
        "<div style='background: linear-gradient(90deg,"
        f"{PALETTE['accent1']},{accent_hex}); "
        "padding:12px; border-radius:10px; color:white; text-align:center;'>"
        f"<div style='font-size:14px; opacity:0.95;'>{title}</div>"
        f"<div style='font-size:24px; font-weight:700; margin-top:6px;'>{value}</div>"
        "</div>"
    )

def load_data(path=DATA_CSV):
    if os.path.exists(path):
        try:
            df = pd.read_csv(path, parse_dates=["date"])
        except Exception:
            df = pd.read_csv(path)
            if 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date'], errors='coerce')
        df.columns = df.columns.str.strip().str.lower()
        if 'amount' in df.columns:
            df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        if 'category' in df.columns:
            df['category'] = df['category'].astype(str).str.strip().str.title()
        df = df.dropna(subset=['date','amount','category']).reset_index(drop=True)
        return df
    else:
        return pd.DataFrame(columns=['date','category','amount','description','user'])

def save_data(df, path=DATA_CSV):
    df.to_csv(path, index=False)

def load_vault():
    if os.path.exists(VAULT_FILE):
        with open(VAULT_FILE,'r') as f:
            return json.load(f)
    v = {"balance":0.0,"goal":3000.0,"rules":{"roundup":{"enabled":True,"to_nearest":10},"autosweep_pct":0.0},"transactions":[]}
    save_vault(v)
    return v

def save_vault(v):
    with open(VAULT_FILE,'w') as f:
        json.dump(v, f, indent=2)

def add_vault_tx(v, tx_type, amount, source):
    tx = {"ts": datetime.utcnow().isoformat(), "type": tx_type, "amount": float(amount), "source": source}
    v['transactions'].append(tx)
    v['balance'] = round(float(v.get('balance',0)) + (amount if tx_type=='deposit' else -amount),2)
    save_vault(v)

def make_excel_report(df, vault):
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='raw_cleaned', index=False)
        if not df.empty:
            df['month'] = df['date'].dt.to_period('M').dt.to_timestamp()
            monthly = df.groupby('month', as_index=False)['amount'].sum().rename(columns={'amount':'total_spent'})
            monthly.to_excel(writer, sheet_name='monthly_summary', index=False)
            cat = df.groupby('category', as_index=False)['amount'].sum().sort_values('amount', ascending=False)
            cat.to_excel(writer, sheet_name='category_summary', index=False)
        vault_df = pd.DataFrame(vault.get('transactions',[]))
        if not vault_df.empty:
            vault_df.to_excel(writer, sheet_name='vault_activity', index=False)
        summary = pd.DataFrame([{'metric':'vault_balance','value':vault.get('balance',0)},
                                {'metric':'vault_goal','value':vault.get('goal',0)}])
        summary.to_excel(writer, sheet_name='summary', index=False)
    output.seek(0)
    return output

# --------------------
# UI
# --------------------
st.title("Personal Finance Tracker — Hackathon MVP")

# Sidebar: Upload, download, clear + settings
with st.sidebar:
    st.header("Data & Settings")
    uploaded = st.file_uploader("Upload CSV / Excel with columns: date, category, amount, description, user", type=['csv','xlsx'], key='uploader1')
    if uploaded is not None:
        bytes_data = uploaded.read()
        with open(DATA_CSV, 'wb') as f:
            f.write(bytes_data)
        st.success(f"Dataset saved to {DATA_CSV}")
    # Download current CSV
    if os.path.exists(DATA_CSV):
        with open(DATA_CSV, 'rb') as f:
            csv_bytes = f.read()
        st.download_button("Download current CSV", data=csv_bytes, file_name=DATA_CSV, mime="text/csv", key='download_csv_sidebar')

    st.markdown("---")
    st.subheader("Quick actions")
    if st.checkbox("I understand this will delete all transactions", key='confirm_clear'):
        if st.button("Clear all transactions (DELETE)", key='clear_all_btn'):
            if os.path.exists(DATA_CSV):
                os.remove(DATA_CSV)
            pd.DataFrame(columns=['date','category','amount','description','user']).to_csv(DATA_CSV, index=False)
            st.success("All transactions cleared.")

    # settings - these are stored to session/vault immediately when changed
    monthly_income = st.number_input("Monthly income (used for savings calc)", min_value=0.0, value=st.session_state.get('monthly_income',30000.0), step=500.0, key='income1')
    st.session_state['monthly_income'] = monthly_income
    savings_goal_pct = st.slider("Savings goal (%)", 0, 100, st.session_state.get('savings_goal_pct',20), key='savings_pct1')
    st.session_state['savings_goal_pct'] = savings_goal_pct

    st.markdown("---")
    st.subheader("Vault settings")
    vault = load_vault()
    vault_goal = st.number_input("Vault goal amount", min_value=0.0, value=float(vault.get('goal',3000.0)), step=100.0, key='vault_goal1')
    roundup_enabled = st.checkbox("Enable round-up micro-savings", value=vault.get('rules',{}).get('roundup',{}).get('enabled',True), key='roundup_enable1')
    roundup_to = st.selectbox("Round up to nearest", options=[5,10,20,50,100], index=1, key='roundup_to1')
    autosweep_pct = st.slider("Auto-sweep % of under-budget remaining at month-end", 0, 100, int(vault.get('rules',{}).get('autosweep_pct',0)), key='autosweep1')

    # Persist vault settings immediately
    vault['goal'] = float(vault_goal)
    vault['rules']['roundup'] = {'enabled': bool(roundup_enabled), 'to_nearest': int(roundup_to)}
    vault['rules']['autosweep_pct'] = float(autosweep_pct)
    save_vault(vault)
    st.write(f"Vault balance: ₹{vault.get('balance',0):.2f}")

# Load data
df = load_data()
vault = load_vault()

# Quick Add form
st.header("Quick Add Expense")
with st.form(key='add_expense_form'):
    c1, c2, c3, c4 = st.columns([2,2,1,3])
    date = c1.date_input("Date", value=datetime.today(), key='qadd_date')
    categories = sorted(df['category'].dropna().unique()) if not df.empty else ['Food','Transport','Groceries','Books','Entertainment','Personal Care']
    category = c2.selectbox("Category", options=categories, key='qadd_cat')
    amount = c3.number_input("Amount", min_value=0.0, value=0.0, step=10.0, key='qadd_amount')
    desc = c4.text_input("Description (optional)", key='qadd_desc')
    user = st.text_input("User (optional)", key='qadd_user')
    submitted = st.form_submit_button("Add Expense", key='qadd_submit')

if submitted:
    new_row = {'date': pd.to_datetime(date), 'category': category, 'amount': float(amount), 'description': desc, 'user': user}
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    save_data(df)
    st.success("Expense added")
    # apply round-up if enabled
    vault = load_vault()
    rr = vault.get('rules',{}).get('roundup',{})
    if rr.get('enabled', False) and float(amount) > 0:
        to_nearest = rr.get('to_nearest', 10)
        rounded = np.ceil(amount / to_nearest) * to_nearest
        spare = rounded - amount
        if spare >= 0.01:
            add_vault_tx(vault, 'deposit', spare, source='roundup')
            st.info(f"Round-up: ₹{spare:.2f} moved to Vault")
    safe_rerun()

st.markdown("---")

# KPIs
col1, col2, col3, col4 = st.columns(4)
if not df.empty:
    df['month'] = df['date'].dt.to_period('M').dt.to_timestamp()
    monthly_total = df.groupby('month')['amount'].sum().reset_index()
    latest_month = monthly_total['month'].max()
    latest_spent = float(monthly_total.loc[monthly_total['month']==latest_month,'amount'].iloc[0])
else:
    latest_month = None
    latest_spent = 0.0

vault = load_vault()
with col1:
    st.metric("Total This Month", f"₹{latest_spent:.2f}")
with col2:
    monthly_income = st.session_state.get('monthly_income', 30000.0)
    savings = monthly_income - latest_spent
    savings_pct = (savings / monthly_income * 100) if monthly_income>0 else 0
    st.metric("Savings % (est)", f"{savings_pct:.1f}%")
with col3:
    st.metric("Vault Balance", f"₹{vault.get('balance',0):.2f}")
with col4:
    st.markdown("**Top categories**")
    if not df.empty:
        top_cats = df.groupby('category')['amount'].sum().sort_values(ascending=False).head(3)
        for c,a in top_cats.items():
            st.write(f"{c}: ₹{a:.0f}")
    else:
        st.write("No data yet")

# Charts: Spending trend (left) + pie (right)
cleft, cright = st.columns([2,1])
with cleft:
    st.subheader("Spending Trend")
    if not df.empty:
        m = df.groupby('month')['amount'].sum().reset_index()
        fig = px.line(m, x='month', y='amount', markers=True, title='Monthly Total Spend', template='pastel_template')
        # make line + markers pure white and thicker
        fig.update_traces(line=dict(width=4, color="#FFFFFF"), marker=dict(size=9, color="#FFFFFF", line=dict(width=2, color="#FFFFFF")))
        fig.update_layout(plot_bgcolor="#000000", paper_bgcolor="#000000",
                          xaxis=dict(tickfont=dict(color="#FFFFFF")), yaxis=dict(tickfont=dict(color="#FFFFFF")))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Add expenses to see trend")
with cright:
    st.subheader("Spending by Category")
    if not df.empty:
        cat = df.groupby('category')['amount'].sum().reset_index()
        fig2 = px.pie(cat, names='category', values='amount', title='Spending by Category', hole=0.35, template='pastel_template')
        fig2.update_traces(textinfo='percent+label', textfont_color="#FFFFFF", textfont_size=15, marker=dict(line=dict(color="#FFFFFF", width=1.5)))
        fig2.update_layout(paper_bgcolor="#000000", plot_bgcolor="#000000", title_font_color="#FFFFFF", legend=dict(font=dict(color="#FFFFFF")))
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No category data yet")

# Transactions table
st.subheader("Recent Transactions")
if not df.empty:
    df_show = df.sort_values('date', ascending=False).reset_index(drop=True)
    st.dataframe(df_show)
    csv_bytes = df.to_csv(index=False).encode('utf-8')
    st.download_button("Download transactions CSV (current)", data=csv_bytes, file_name="transactions.csv", mime="text/csv", key='download_csv_page')
else:
    st.write("No transactions yet. Use Quick Add or upload CSV.")

# Vault controls
st.markdown("---")
st.header("Emergency Vault")
vcol1, vcol2, vcol3 = st.columns([2,1,1])
with vcol1:
    vault = load_vault()
    st.metric("Vault Balance", f"₹{vault.get('balance',0):.2f}")
    st.write(f"Goal: ₹{vault.get('goal',0):.0f} ({(vault.get('balance',0)/vault.get('goal',1))*100:.0f}%)")
    st.write("Active Rules:")
    st.code(json.dumps(vault.get('rules',{}), indent=2))
with vcol2:
    deposit_amt = st.number_input("Deposit to Vault (one-time)", min_value=0.0, value=0.0, step=10.0, key='deposit_amt')
    if st.button("Deposit", key='deposit_btn'):
        if deposit_amt>0:
            vault = load_vault()
            add_vault_tx(vault, 'deposit', deposit_amt, source='manual')
            st.success(f"Deposited ₹{deposit_amt:.2f} to Vault")
            safe_rerun()
        else:
            st.error("Enter an amount > 0")
with vcol3:
    withdraw_amt = st.number_input("Withdraw from Vault", min_value=0.0, value=0.0, step=10.0, key='withdraw_amt')
    if st.button("Withdraw", key='withdraw_btn'):
        vault = load_vault()
        if withdraw_amt>0 and withdraw_amt <= vault.get('balance',0):
            add_vault_tx(vault, 'withdraw', withdraw_amt, source='manual_withdraw')
            st.success(f"Withdrawn ₹{withdraw_amt:.2f} from Vault")
            safe_rerun()
        else:
            st.error("Invalid withdraw amount (must be <= balance)")

# Predictive Buffer
st.markdown("---")
st.subheader("Predictive Buffer (Suggested)")
st.caption("Predictive Buffer requires ≥ 3 months of monthly data to produce reliable suggestions.")

suggested_topup_weekly = 0.0
suggested_topup_monthly = 0.0
prediction_explanation = "Not enough data to predict (need >= 3 months)."
predicted_with_margin = 0.0

col_p1, col_p2 = st.columns([1,1])
with col_p1:
    margin = st.slider("Safety margin (%)", min_value=0, max_value=50, value=10, key='margin1')/100.0
with col_p2:
    buffer_pct = st.slider("Buffer percent of predicted spend (%)", min_value=0, max_value=100, value=25, key='buffer1')/100.0

if not df.empty and 'month' in df.columns:
    monthly = df.groupby('month', as_index=False)['amount'].sum().sort_values('month')
    if len(monthly) >= 3:
        monthly['prev'] = monthly['amount'].shift(1)
        monthly_valid = monthly.dropna(subset=['prev']).reset_index(drop=True)
        if not monthly_valid.empty:
            monthly_valid['change'] = monthly_valid['amount'] - monthly_valid['prev']
            avg_change = monthly_valid['change'].mean()
            last_month_amount = monthly['amount'].iloc[-1]
            predicted_next = max(0.0, last_month_amount + avg_change)
            predicted_with_margin = predicted_next * (1.0 + float(margin))
            suggested_topup_monthly = round(predicted_with_margin * float(buffer_pct), 2)
            suggested_topup_weekly = round(suggested_topup_monthly / 4.0, 2)
            prediction_explanation = (
                f"Predicted next month spend ≈ ₹{predicted_next:.0f} (avg monthly change {avg_change:.1f}). "
                f"With {int(margin*100)}% safety margin: ₹{predicted_with_margin:.0f}. "
                f"Suggested Vault buffer ({int(buffer_pct*100)}%): ₹{suggested_topup_monthly:.0f} → ₹{suggested_topup_weekly:.0f}/week."
            )
    else:
        prediction_explanation = "Not enough months to predict; add more data (need ≥ 3 months)."

st.write(prediction_explanation)

# Plot historical + prediction
if not df.empty and 'month' in df.columns:
    monthly_series = df.groupby('month')['amount'].sum().sort_index()
    if len(monthly_series) >= 1:
        last_month_ts = monthly_series.index.max()
        next_month_ts = last_month_ts + pd.DateOffset(months=1)
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=monthly_series.index,
            y=monthly_series.values,
            mode='lines+markers',
            name='Actual',
            line=dict(color='#FFFFFF', width=3),
            marker=dict(size=8, color='#FFFFFF'),
            hovertemplate='%{x|%b %Y}: ₹%{y:.0f}<extra></extra>'
        ))
        if predicted_with_margin and predicted_with_margin > 0:
            fig.add_trace(go.Scatter(
                x=[monthly_series.index.max(), next_month_ts],
                y=[monthly_series.values[-1], predicted_with_margin],
                mode='lines+markers+text',
                name='Projection',
                line=dict(dash='dash', width=3, color='#FFFFFF'),
                marker=dict(size=8, color='#FFFFFF'),
                text=[None, f"₹{predicted_with_margin:.0f}"],
                textposition='top center',
                hovertemplate='%{x|%b %Y}: ₹%{y:.0f}<extra></extra>'
            ))
            fig.add_annotation(
                x=next_month_ts,
                y=predicted_with_margin,
                text=f"Pred: ₹{predicted_with_margin:.0f}",
                showarrow=True,
                arrowhead=2,
                ax=0,
                ay=-30,
                bgcolor="rgba(255,255,255,0.05)",
                bordercolor="rgba(255,255,255,0.2)",
                font=dict(color="#FFFFFF")
            )

        fig.update_layout(
            title='Historical Monthly Spend + Predicted Next Month',
            xaxis_title='Month',
            yaxis_title='Amount (₹)',
            template='pastel_template',
            height=360,
            margin=dict(l=40, r=20, t=60, b=40),
            paper_bgcolor="#000000",
            plot_bgcolor="#000000",
            font=dict(color="#FFFFFF")
        )
        st.plotly_chart(fig, use_container_width=True)

# Animated summary cards + Vault progress
col1, col2, col3 = st.columns(3)
ph1 = col1.empty(); ph2 = col2.empty(); ph3 = col3.empty()
progress_col, _ = st.columns([1, 4])
prog_ph = progress_col.empty()

frames = 25
frame_sleep = 0.02
target_pred = int(predicted_with_margin) if predicted_with_margin else 0
target_topup = int(suggested_topup_monthly) if suggested_topup_monthly else 0
target_week = int(suggested_topup_weekly) if suggested_topup_weekly else 0

for i in range(1, frames + 1):
    frac = i / frames
    v_pred = int(target_pred * frac)
    v_top = int(target_topup * frac)
    v_week = int(target_week * frac)

    ph1.markdown(gradient_card_html("Predicted Spend", f"₹{v_pred:,}", PALETTE['accent3']), unsafe_allow_html=True)
    ph2.markdown(gradient_card_html("Vault Top-Up", f"₹{v_top:,}", PALETTE['accent2']), unsafe_allow_html=True)
    ph3.markdown(gradient_card_html("Weekly Deposit", f"₹{v_week:,}", PALETTE['accent3']), unsafe_allow_html=True)

    try:
        vault_balance = float(vault.get('balance', 0))
        vault_goal = float(vault.get('goal', 1))
        progress_target = min(1.0, vault_balance / vault_goal) if vault_goal > 0 else 0.0
    except Exception:
        progress_target = 0.0

    prog_val = int(progress_target * 100 * frac)
    prog_ph.progress(prog_val)
    time.sleep(frame_sleep)

ph1.markdown(gradient_card_html("Predicted Spend", f"₹{target_pred:,}", PALETTE['accent3']), unsafe_allow_html=True)
ph2.markdown(gradient_card_html("Vault Top-Up", f"₹{target_topup:,}", PALETTE['accent2']), unsafe_allow_html=True)
ph3.markdown(gradient_card_html("Weekly Deposit", f"₹{target_week:,}", PALETTE['accent3']), unsafe_allow_html=True)

try:
    final_prog = int(min(1.0, float(vault.get('balance',0))/float(vault.get('goal',1))) * 100)
except Exception:
    final_prog = 0
prog_ph.progress(final_prog)

# Apply suggested top-up button
if suggested_topup_monthly > 0:
    if st.button("✨ Apply Suggested Deposit to Vault", key='apply_suggested'):
        vault = load_vault()
        add_vault_tx(vault, 'deposit', suggested_topup_monthly, source='predictive_buffer')
        st.success(f"✅ Deposited ₹{suggested_topup_monthly:.2f} to Vault!")
        safe_rerun()
else:
    st.info("📈 Add more monthly data to enable prediction.")

# Overspend detection
st.markdown("---")
st.subheader("Overspend Alerts")
if not df.empty:
    daily = df.groupby('date', as_index=False)['amount'].sum()
    threshold = daily['amount'].mean() + 1.5 * daily['amount'].std()
    overs = daily[daily['amount'] > threshold]
    if not overs.empty:
        st.warning(f"{len(overs)} overspend days detected. Threshold = ₹{threshold:.2f}")
        st.dataframe(overs)
    else:
        st.success("No overspend days detected")
else:
    st.info("No data to analyze")

# Auto-sweep simulation
st.markdown("---")
if st.button("Run month-end auto-sweep (simulate)", key='autosweep_sim'):
    if not df.empty:
        cur_month = df['month'].max()
        month_total = df.loc[df['month']==cur_month,'amount'].sum()
    else:
        month_total = 0
    budget = st.session_state.get('monthly_income', 30000.0)
    remaining = max(0, budget - month_total)
    pct = vault.get('rules',{}).get('autosweep_pct',0)
    to_move = remaining * (pct/100.0)
    if to_move > 0.01:
        add_vault_tx(vault, 'deposit', round(to_move,2), source='autosweep')
        st.success(f"Auto-sweep moved ₹{to_move:.2f} to Vault")
        safe_rerun()
    else:
        st.info("No auto-sweep performed (either zero pct or no remaining budget)")

# Export Excel report
st.markdown("---")
if st.button("Generate Excel report", key='gen_report'):
    report = make_excel_report(df, vault)
    st.session_state['_last_report'] = report.getvalue() if hasattr(report, 'getvalue') else report.read()
    st.success("Report generated — click download below.")

if st.session_state.get('_last_report', None):
    st.download_button("Download report.xlsx", data=st.session_state['_last_report'],
                       file_name="monthly_report.xlsx",
                       mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                       key='download_report_btn')

st.caption("Hackathon MVP — for production, use a DB, authentication, and scheduled backend tasks.")
