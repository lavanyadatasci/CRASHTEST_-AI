import streamlit as st
import numpy as np
import pandas as pd
import sqlite3
import json
import os
import hashlib
import hmac
import secrets
from datetime import datetime

# =========================================================
# CRASHTEST AI | Streamlit Business Intelligence Platform
# =========================================================

st.set_page_config(
    page_title="CRASHTEST AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

DB_PATH = "crashtest_ai.db"

COGS_RATES = {
    "Cafe": 0.35,
    "Restaurant": 0.40,
    "Retail": 0.50,
    "Technology": 0.20,
    "Service": 0.25,
    "Other": 0.40,
}


def money(value):
    """Format a numeric amount as Indian Rupees."""
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return "₹0.00"


def status_for(probability):
    """Convert survival probability into a dashboard health label and CSS class."""
    probability = float(probability)
    if probability >= 80:
        return "Healthy", "status-pill"
    if probability >= 50:
        return "Needs Attention", "status-pill status-warn"
    return "High Risk", "status-pill status-risk"

NAV_ITEMS = [
    "Setup",
    "Overview",
    "Analysis",
    "Simulation",
    "Risk",
    "What-if",
    "Break-even",
    "Reports",
]

# -------------------------- THEME --------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
:root { color-scheme: dark; }
html, body, [class*="css"] { font-family: Inter, sans-serif; }
.stApp {
    background: #11131D;
    color: #F4F5FA;
}
[data-testid="stHeader"] { background: rgba(17,19,29,0.96); }
[data-testid="stSidebar"] {
    background: #1C1F2B;
    border-right: 1px solid #343849;
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.4rem; }
[data-testid="stSidebar"] * { color: #F3F4FA; }
h1, h2, h3, h4 { color: #F7F7FC !important; letter-spacing: -0.5px; }
p, label, .stMarkdown { color: #D9DCE8; }
div[data-testid="stMetric"] {
    background: linear-gradient(145deg,#252A3B,#202536);
    border: 1px solid #3B4258;
    padding: 17px 18px;
    border-radius: 16px;
}
div[data-testid="stMetricLabel"] { color: #AEB7D0 !important; }
div[data-testid="stMetricValue"] { color: #FFFFFF !important; font-weight: 800; }
div[data-testid="stMetricDelta"] { color: #A9E8C4 !important; }
div[data-testid="stTabs"] button { color: #DCE0F0; }
.stButton > button, .stDownloadButton > button {
    border-radius: 10px;
    border: 1px solid #6554B8;
    background: #6652D8;
    color: white;
    font-weight: 700;
    min-height: 42px;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    border-color: #9A8BFF;
    background: #7865EB;
    color: white;
}
.stTextInput input, .stNumberInput input, .stSelectbox div,
.stTextArea textarea {
    background: #202536 !important;
    color: #F7F7FC !important;
}
[data-baseweb="select"] > div {
    background: #202536 !important;
    color: #F7F7FC !important;
    border-color: #414960 !important;
}
div[data-testid="stForm"] {
    background: #1C2030;
    border: 1px solid #373E53;
    border-radius: 16px;
    padding: 20px;
}
hr { border-color: #363B4D; }
.block-container {
    max-width: 860px;
    width: 100%;
    padding: 2.6rem 1.5rem 3rem 1.5rem;
    margin-left: auto;
    margin-right: auto;
}
.main .block-container h1,
.main .block-container h2,
.main .block-container h3 {
    text-align: center;
}
.main .block-container [data-testid="stCaptionContainer"] {
    text-align: center;
}
.main .block-container div[data-testid="stProgressBar"] {
    max-width: 760px;
    margin-left: auto;
    margin-right: auto;
}
.main .block-container div[data-testid="stForm"] {
    max-width: 760px;
    margin-left: auto;
    margin-right: auto;
}
.app-main-title {
    text-align: center;
    display: block;
    position: relative;
    overflow: visible;
    font-size: 27px;
    font-weight: 800;
    line-height: 1.5;
    letter-spacing: 1px;
    color: #A998FF;
    padding: 6px 0 2px 0;
    margin: 0 0 4px 0;
}
.app-main-subtitle {
    text-align: center;
    color: #AAB2C8;
    font-size: 10px;
    letter-spacing: 2px;
    line-height: 1.6;
    margin-bottom: 22px;
}
.page-heading {
    text-align: center;
    margin: 0 auto 8px auto;
}
.page-heading p {
    color: #AAB2C8;
    font-size: 13px;
    margin-top: 4px;
}
.brand-title { font-size: 22px; font-weight: 800; letter-spacing: .3px; }
.brand-sub { font-size: 10px; color: #9DA9C8; letter-spacing: 1.4px; }
.page-kicker { color: #A9B6D4; font-size: 11px; font-weight: 800; letter-spacing: 1.6px; }
.hero {
    background: linear-gradient(115deg,#242A42 0%,#30265A 58%,#382B69 100%);
    border: 1px solid #4B4775;
    border-radius: 19px;
    padding: 27px 30px;
    margin: 12px 0 20px 0;
}
.hero h2 { margin: 8px 0 8px 0; font-size: 27px; }
.hero p { color: #C7CBE0; margin-bottom: 0; }
.panel {
    background: #1D2231;
    border: 1px solid #363E54;
    border-radius: 16px;
    padding: 18px 20px;
    margin-bottom: 14px;
}
.panel-title { color: #F4F5FA; font-weight: 750; font-size: 16px; margin-bottom: 4px; }
.muted { color: #AAB2C8; font-size: 12px; }
.status-pill {
    display: inline-block; padding: 7px 12px; border-radius: 20px;
    background: #174C3C; color: #A8F0D0; font-size: 10px;
    font-weight: 800; letter-spacing: .6px;
}
.status-warn { background: #5B4320; color: #FFE0A0; }
.status-risk { background: #5B2933; color: #FFC0C9; }
.small-stat { color:#AEB7D0; font-size:11px; font-weight:700; letter-spacing:.8px; }
.big-stat { color:white; font-size:27px; font-weight:800; margin-top:5px; }
div[data-testid="stProgressBar"] > div > div { background-color: #8069F2; }

/* Compact centered workspace */
.main .block-container > div {
    max-width: 100%;
}
.main .block-container h1 {
    line-height: 1.35 !important;
    padding-top: 4px;
    overflow: visible;
}
.main .block-container h2,
.main .block-container h3 {
    line-height: 1.35 !important;
}
.main .block-container div[data-testid="stNumberInput"],
.main .block-container div[data-testid="stTextInput"],
.main .block-container div[data-testid="stSelectbox"],
.main .block-container div[data-testid="stSlider"] {
    max-width: 100%;
}
@media (max-width: 900px) {
    .block-container {
        max-width: 100%;
        padding: 1.5rem 1rem 2rem 1rem;
    }
}
</style>
""", unsafe_allow_html=True)


# -------------------------- DATABASE --------------------------

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS workspaces (
            user_id INTEGER PRIMARY KEY,
            details TEXT NOT NULL,
            results TEXT,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt.encode("utf-8"), 260000
    ).hex()
    return f"{salt}${digest}"


def verify_password(password, stored):
    try:
        salt, expected = stored.split("$", 1)
        actual = hash_password(password, salt).split("$", 1)[1]
        return hmac.compare_digest(actual, expected)
    except (ValueError, AttributeError):
        return False


def default_details():
    return {
        "name": "My Startup",
        "type": "Cafe",
        "investment": 500000,
        "price": 200,
        "customers": 1000,
        "rent": 30000,
        "expenses": 20000,
        "marketing": 10000,
        "months": 12,
        "runs": 1000,
    }


def load_workspace(user_id):
    conn = db()
    row = conn.execute(
        "SELECT details, results FROM workspaces WHERE user_id=?",
        (user_id,)
    ).fetchone()
    conn.close()
    if not row:
        return default_details(), None
    try:
        details = json.loads(row["details"])
        results = json.loads(row["results"]) if row["results"] else None
        return details, results
    except (TypeError, json.JSONDecodeError):
        return default_details(), None


def save_workspace():
    if not st.session_state.get("logged_in"):
        return
    conn = db()
    conn.execute("""
        INSERT INTO workspaces(user_id, details, results, updated_at)
        VALUES(?,?,?,?)
        ON CONFLICT(user_id) DO UPDATE SET
            details=excluded.details,
            results=excluded.results,
            updated_at=excluded.updated_at
    """, (
        st.session_state.user_id,
        json.dumps(st.session_state.details),
        json.dumps(st.session_state.results) if st.session_state.results else None,
        datetime.now().isoformat(timespec="seconds"),
    ))
    conn.commit()
    conn.close()


init_db()


# -------------------------- SESSION --------------------------

def init_session():
    initial = {
        "logged_in": False,
        "user_id": None,
        "email": "",
        "details": default_details(),
        "results": None,
        "onboarding_step": 0,
        "page_choice": "Overview",
        "page_to_set": None,
        "auth_mode": "Login",
    }
    for key, value in initial.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session()


def navigate(page):
    st.session_state.page_to_set = page
    st.rerun()


# -------------------------- AUTH --------------------------

def create_account(email, password, confirm):
    email = email.strip().lower()
    if not email or "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return False, "Enter a valid email address."
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if password != confirm:
        return False, "Passwords do not match."
    conn = db()
    try:
        conn.execute(
            "INSERT INTO users(email,password_hash,created_at) VALUES(?,?,?)",
            (email, hash_password(password), datetime.now().isoformat(timespec="seconds"))
        )
        conn.commit()
        return True, "Account created. Please log in."
    except sqlite3.IntegrityError:
        return False, "This email is already registered."
    finally:
        conn.close()


def login(email, password):
    email = email.strip().lower()
    conn = db()
    row = conn.execute(
        "SELECT id,email,password_hash FROM users WHERE email=?",
        (email,)
    ).fetchone()
    conn.close()
    if row and verify_password(password, row["password_hash"]):
        details, results = load_workspace(row["id"])
        st.session_state.logged_in = True
        st.session_state.user_id = row["id"]
        st.session_state.email = row["email"]
        st.session_state.details = details
        st.session_state.results = results
        st.session_state.onboarding_step = 0
        st.session_state.page_to_set = (
            "Overview" if results else "Setup"
        )
        return True
    return False


def auth_page():
    st.markdown("<br><br>", unsafe_allow_html=True)
    left, center, right = st.columns([1, 1.15, 1])
    with center:
        st.markdown("""
        <div style="text-align:center;margin-bottom:24px">
          <div style="font-size:48px">📊</div>
          <div style="font-size:32px;font-weight:800;color:#A998FF">CRASHTEST AI</div>
          <div style="color:#AAB2C8;font-size:13px">BUSINESS INTELLIGENCE PLATFORM</div>
          <p style="color:#C4C9D9;margin-top:15px">Stress-test your business idea before you invest.</p>
        </div>
        """, unsafe_allow_html=True)
        tab_login, tab_register = st.tabs(["Login", "Create account"])
        with tab_login:
            with st.form("login_form"):
                email = st.text_input("Email address", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Sign in", width="stretch")
            if submitted:
                if login(email, password):
                    st.rerun()
                st.error("Email or password is incorrect.")
        with tab_register:
            with st.form("register_form"):
                new_email = st.text_input("Email address", key="reg_email")
                new_password = st.text_input("Create password", type="password", key="reg_password")
                confirm = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button("Create account", width="stretch")
            if submitted:
                ok, message = create_account(new_email, new_password, confirm)
                (st.success if ok else st.error)(message)


# -------------------------- SIMULATION ENGINE --------------------------

MODEL_VERSION = 2

def simulate_business(details, seed=42):
    """
    Monte Carlo business simulation with:
    - Random demand variation
    - Severe market downturns
    - Prolonged customer losses
    - Unexpected operating cost increases
    - Rent shocks
    - Monthly cost inflation
    - Real cash depletion and survival calculations
    """

    rng = np.random.default_rng(seed)

    runs = max(100, int(details["runs"]))
    months = max(3, int(details["months"]))

    cogs = COGS_RATES[details["type"]]

    investment = float(details["investment"])
    price = float(details["price"])
    customers = float(details["customers"])
    rent = float(details["rent"])
    expenses = float(details["expenses"])
    marketing = float(details["marketing"])

    month_no = np.arange(1, months + 1)

    # -------------------------------------------------
    # 1. INITIAL WORKING CAPITAL
    # -------------------------------------------------

    # Assume 60% of investment is committed to setup/assets.
    # Remaining 40% is available for operating cash.
    starting_cash = investment * 0.40

    # -------------------------------------------------
    # 2. BASELINE CUSTOMER DEMAND
    # -------------------------------------------------

    demand_factor = np.clip(
        rng.normal(1.0, 0.25, runs),
        0.20,
        1.80
    )

    growth = rng.normal(0.001, 0.035, runs)

    monthly_noise = rng.normal(
        0,
        0.13,
        (runs, months)
    )

    customer_paths = (
        customers
        * demand_factor[:, None]
        * np.clip(
            1 + growth[:, None] * month_no,
            0.20,
            2.0
        )
        * (1 + monthly_noise)
    )

    customer_paths = np.maximum(customer_paths, 0)

    # -------------------------------------------------
    # 3. MARKET DOWNTURN SIMULATION
    # -------------------------------------------------

    # Some scenarios experience a significant demand decline.
    downturn_flag = rng.random(runs) < 0.25

    downturn_start = rng.integers(
        1,
        months + 1,
        runs
    )

    downturn_duration = rng.integers(
        2,
        min(9, months + 1),
        runs
    )

    downturn_severity = rng.uniform(
        0.20,
        0.55,
        runs
    )

    downturn_multiplier = np.ones((runs, months))

    for i in range(runs):

        if downturn_flag[i]:

            start = downturn_start[i] - 1

            end = min(
                months,
                start + downturn_duration[i]
            )

            downturn_multiplier[i, start:end] = (
                downturn_severity[i]
            )

    customer_paths *= downturn_multiplier

    # -------------------------------------------------
    # 4. REVENUE
    # -------------------------------------------------

    revenue = customer_paths * price

    # -------------------------------------------------
    # 5. VARIABLE COSTS
    # -------------------------------------------------

    cost_factor = np.clip(
        rng.normal(1.0, 0.12, (runs, months)),
        0.70,
        1.70
    )

    variable_cost = (
        revenue
        * cogs
        * cost_factor
    )

    # -------------------------------------------------
    # 6. RENT AND OPERATING COST SHOCKS
    # -------------------------------------------------

    rent_shock_flag = rng.random(runs) < 0.30

    rent_shock_month = rng.integers(
        1,
        months + 1,
        runs
    )

    rent_shock_pct = rng.uniform(
        0.08,
        0.30,
        runs
    )

    rent_paths = np.full(
        (runs, months),
        rent
    )

    rent_paths *= (
        1
        + (
            rent_shock_flag[:, None]
            & (
                month_no >= rent_shock_month[:, None]
            )
        ) * rent_shock_pct[:, None]
    )

    # Other operating expenses can increase unexpectedly.
    expense_shock_flag = rng.random(runs) < 0.25

    expense_shock = rng.uniform(
        0.10,
        0.35,
        runs
    )

    expense_multiplier = np.ones((runs, months))

    for i in range(runs):

        if expense_shock_flag[i]:

            start = rng.integers(0, months)

            expense_multiplier[i, start:] += (
                expense_shock[i]
            )

    # -------------------------------------------------
    # 7. MONTHLY COST INFLATION
    # -------------------------------------------------

    inflation_rate = rng.normal(
        0.005,
        0.003,
        (runs, months)
    )

    inflation_rate = np.clip(
        inflation_rate,
        0,
        0.015
    )

    inflation_multiplier = np.cumprod(
        1 + inflation_rate,
        axis=1
    )

    fixed_cost = (
        rent_paths
        + expenses * expense_multiplier
        + marketing
    ) * inflation_multiplier

    # -------------------------------------------------
    # 8. UNEXPECTED EMERGENCY EXPENSES
    # -------------------------------------------------

    emergency_flag = rng.random((runs, months)) < 0.025

    emergency_amount = rng.uniform(
        10000,
        60000,
        (runs, months)
    )

    emergency_cost = (
        emergency_flag * emergency_amount
    )

    # -------------------------------------------------
    # 9. CALCULATE PROFIT
    # -------------------------------------------------

    total_cost = (
        variable_cost
        + fixed_cost
        + emergency_cost
    )

    profit = revenue - total_cost

    # -------------------------------------------------
    # 10. CASH FLOW
    # -------------------------------------------------

    cash = np.column_stack([
        np.full(runs, starting_cash),
        starting_cash + np.cumsum(profit, axis=1)
    ])

    # -------------------------------------------------
    # 11. SURVIVAL AND FAILURE CALCULATION
    # -------------------------------------------------

    # A scenario fails if cash becomes negative
    # at any point during the forecast.

    survival = np.all(cash >= 0, axis=1)

    survived = int(np.sum(survival))
    failed = int(runs - survived)

    survival_probability = (
        survived / runs
    ) * 100

    failure_probability = (
        failed / runs
    ) * 100

    # -------------------------------------------------
    # 12. BEST, MEDIAN AND WORST SCENARIOS
    # -------------------------------------------------

    final_cash = cash[:, -1]

    order = np.argsort(final_cash)

    worst_index = order[
        int(0.10 * (runs - 1))
    ]

    median_index = order[
        int(0.50 * (runs - 1))
    ]

    best_index = order[
        int(0.90 * (runs - 1))
    ]

    worst = cash[worst_index]
    realistic = cash[median_index]
    best = cash[best_index]

    # -------------------------------------------------
    # 13. RETURN RESULTS
    # -------------------------------------------------

    return {
        "model_version": MODEL_VERSION,

        "worst": worst.tolist(),
        "realistic": realistic.tolist(),
        "best": best.tolist(),

        "probability": float(survival_probability),
        "failure_probability": float(failure_probability),

        "survived": survived,
        "failed": failed,

        "median_cash": float(np.median(final_cash)),

        "median_revenue": float(
            np.median(np.sum(revenue, axis=1))
        ),

        # First calculate each scenario's average monthly profit,
        # then take the median across scenarios.
        "median_monthly_profit": float(
            np.median(np.mean(profit, axis=1))
        ),

        "monthly_revenue": np.median(
            revenue, axis=0
        ).tolist(),

        "monthly_profit": np.median(
            profit, axis=0
        ).tolist(),

        "monthly_cost": np.median(
            total_cost, axis=0
        ).tolist(),

        "cash_paths": cash.tolist(),

        "profit_paths": profit.tolist(),

        "revenue_paths": revenue.tolist(),

        "months": months,

        "runs": runs,

        "starting_cash": starting_cash,

        "downturn_scenarios": int(
            np.sum(downturn_flag)
        ),
    }



# -------------------------- SHARED HEADER --------------------------

def page_header(title, subtitle=None):
    st.markdown(
        '<div class="app-main-title">CRASHTEST AI</div>'
        '<div class="app-main-subtitle">BUSINESS INTELLIGENCE</div>',
        unsafe_allow_html=True
    )
    st.markdown(f'<div class="page-heading"><h1>{title}</h1>'
                f'<p>{subtitle or ""}</p></div>', unsafe_allow_html=True)
    st.divider()


# -------------------------- ONBOARDING --------------------------

def onboarding_page():
    details = st.session_state.details
    step = st.session_state.onboarding_step
    page_header("Setup", "Enter your business details.")
    st.progress((step + 1) / 6)
    st.caption(f"STEP {step + 1} / 6  ·  {['BUSINESS','INVESTMENT','PRICE & DEMAND','COSTS','FORECAST','REVIEW'][step]}")

    if step == 0:
        st.subheader("01 · Business details")
        name = st.text_input("Business name", value=details["name"], key="ob_name")
        category = st.selectbox("Business category", list(COGS_RATES), index=list(COGS_RATES).index(details["type"]), key="ob_category")
        st.info("The category determines the model's assumed cost-of-goods rate.")
    elif step == 1:
        st.subheader("02 · Investment")
        investment = st.number_input("Total startup investment (₹)", min_value=1, value=int(details["investment"]), step=10000, key="ob_investment")
        st.caption("The current model assumes 40% of this amount is available as operating cash.")
    elif step == 2:
        st.subheader("03 · Price & demand")
        c1, c2 = st.columns(2)
        with c1:
            price = st.number_input("Average selling price (₹)", min_value=1, value=int(details["price"]), step=10, key="ob_price")
        with c2:
            customers = st.number_input("Expected customers per month", min_value=1, value=int(details["customers"]), step=50, key="ob_customers")
    elif step == 3:
        st.subheader("04 · Monthly costs")
        c1, c2 = st.columns(2)
        with c1:
            rent = st.number_input("Rent (₹ / month)", min_value=0, value=int(details["rent"]), step=1000, key="ob_rent")
            expenses = st.number_input("Other operating expenses (₹ / month)", min_value=0, value=int(details["expenses"]), step=1000, key="ob_expenses")
        with c2:
            marketing = st.number_input("Marketing cost (₹ / month)", min_value=0, value=int(details["marketing"]), step=1000, key="ob_marketing")
    elif step == 4:
        st.subheader("05 · Forecast")
        month_options = [3, 6, 12, 18, 24, 36, 60, 120]
        run_options = [100, 500, 1000, 2000, 5000, 10000]
        months = st.selectbox("Forecast period", month_options, index=month_options.index(details["months"]), format_func=lambda x: f"{x} months", key="ob_months")
        runs = st.select_slider("Simulation runs", options=run_options, value=details["runs"], key="ob_runs")
        st.caption("A higher number of runs gives a larger sample of simulated scenarios.")
    else:
        st.subheader("06 · Review")
        d1, d2 = st.columns(2)
        with d1:
            st.metric("Business", details["name"])
            st.metric("Category", details["type"])
            st.metric("Investment", money(details["investment"]))
            st.metric("Average selling price", money(details["price"]))
        with d2:
            st.metric("Monthly customers", f'{details["customers"]:,}')
            st.metric("Monthly rent", money(details["rent"]))
            st.metric("Other expenses", money(details["expenses"]))
            st.metric("Marketing", money(details["marketing"]))
        st.info(f'Forecast: {details["months"]} months · {details["runs"]:,} simulation runs')

    st.divider()
    back, spacer, forward = st.columns([1, 2, 2])
    with back:
        if step > 0 and st.button("← Back", width="stretch"):
            st.session_state.onboarding_step -= 1
            st.rerun()
    with forward:
        if step < 5:
            if st.button("Continue →", type="primary", width="stretch"):
                if step == 0:
                    if not name.strip():
                        st.error("Enter a business name.")
                        st.stop()
                    details.update({"name": name.strip(), "type": category})
                elif step == 1:
                    details["investment"] = int(investment)
                elif step == 2:
                    details.update({"price": int(price), "customers": int(customers)})
                elif step == 3:
                    details.update({"rent": int(rent), "expenses": int(expenses), "marketing": int(marketing)})
                elif step == 4:
                    details.update({"months": int(months), "runs": int(runs)})
                st.session_state.details = details
                save_workspace()
                st.session_state.onboarding_step += 1
                st.rerun()
        else:
            if st.button("🚀 Run business simulation", type="primary", width="stretch"):
                with st.spinner("Running Monte Carlo scenarios..."):
                    st.session_state.results = simulate_business(details)
                save_workspace()
                navigate("Overview")


# -------------------------- OVERVIEW --------------------------

def overview_page():
    d = st.session_state.details
    r = st.session_state.results
    page_header("Overview", f'{d["name"]} · {d["type"]} · Business intelligence dashboard')
    if not r:
        st.markdown("""
        <div class="hero">
          <div class="page-kicker">BUSINESS COMMAND CENTER</div>
          <h2>Welcome to your business workspace 👋</h2>
          <p>Complete your business profile and run a simulation to see your forecast, cash flow and risk signals.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start business setup", type="primary"):
            navigate("Setup")
        return

    status, css = status_for(r["probability"])
    st.markdown(f"""
    <div class="hero">
      <div style="display:flex;justify-content:space-between;gap:15px;align-items:center;flex-wrap:wrap">
        <div class="page-kicker">BUSINESS COMMAND CENTER · LIVE MODEL OUTPUT</div>
        <span class="{css}">● {status}</span>
      </div>
      <h2>Good overview, {d["name"]} 👋</h2>
      <p>Your {d["type"]} outlook across the next {d["months"]} months. Explore projected cash flow, financial performance and risk signals below.</p>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🎯 Survival probability", f'{r["probability"]:.1f}%', help="Share of simulated paths that never fell below zero cash.")
    c2.metric("💰 Forecast revenue", money(r["median_revenue"]), help="Median total revenue across simulation paths.")
    c3.metric("📈 Average monthly profit", money(r["median_monthly_profit"]))
    c4.metric("🏦 Projected end cash", money(r["median_cash"]), help="Median ending cash in the model.")

    left, right = st.columns([1.8, 1])
    with left:
        st.markdown('<div class="panel"><div class="panel-title">Cash flow outlook</div><div class="muted">Best, realistic and worst simulated cash paths</div></div>', unsafe_allow_html=True)
        cash_df = pd.DataFrame({
            "Worst case": r["worst"],
            "Realistic case": r["realistic"],
            "Best case": r["best"],
        }, index=range(d["months"] + 1))
        cash_df.index.name = "Month"
        st.line_chart(cash_df, width="stretch")
    with right:
        st.markdown('<div class="panel"><div class="panel-title">Business health score</div><div class="muted">Estimated probability of staying above zero cash</div></div>', unsafe_allow_html=True)
        st.metric("Health score", f'{r["probability"]:.1f}/100')
        st.progress(r["probability"] / 100)
        st.caption("Model-based indicator, not a guarantee of actual business performance.")
        st.metric("Successful scenarios", f'{r["survived"]:,}')
        st.metric("Failed scenarios", f'{r["failed"]:,}')

    st.subheader("Monthly performance snapshot")
    monthly = pd.DataFrame({
        "Revenue": r["monthly_revenue"],
        "Profit": r["monthly_profit"],
        "Operating cost": r["monthly_cost"],
    }, index=range(1, d["months"] + 1))
    monthly.index.name = "Month"
    st.area_chart(monthly[["Revenue", "Operating cost"]], width="stretch")
    st.dataframe(monthly.style.format("₹{:,.0f}"), width="stretch")


# -------------------------- BUSINESS ANALYSIS --------------------------

def business_analysis_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Analysis", "Review revenue, costs and profit.")
    monthly_revenue = d["customers"] * d["price"]
    variable_cost = monthly_revenue * COGS_RATES[d["type"]]
    fixed_cost = d["rent"] + d["expenses"] + d["marketing"]
    estimated_profit = monthly_revenue - variable_cost - fixed_cost
    contribution = monthly_revenue - variable_cost
    margin = (contribution / monthly_revenue * 100) if monthly_revenue else 0
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Expected monthly revenue", money(monthly_revenue))
    c2.metric("Estimated monthly costs", money(variable_cost + fixed_cost))
    c3.metric("Estimated monthly profit", money(estimated_profit))
    c4.metric("Contribution margin", f"{margin:.1f}%")
    st.subheader("Business profile")
    a, b = st.columns(2)
    with a:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.write("**Business information**")
        st.write(f'Business name: **{d["name"]}**')
        st.write(f'Category: **{d["type"]}**')
        st.write(f'Initial investment: **{money(d["investment"])}**')
        st.write(f'Forecast duration: **{d["months"]} months**')
        st.markdown('</div>', unsafe_allow_html=True)
    with b:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.write("**Cost assumptions**")
        st.write(f'COGS assumption: **{COGS_RATES[d["type"]]*100:.0f}% of revenue**')
        st.write(f'Fixed monthly costs: **{money(fixed_cost)}**')
        st.write(f'Variable monthly costs: **{money(variable_cost)}**')
        st.markdown('</div>', unsafe_allow_html=True)
    st.subheader("Monthly revenue and cost composition")
    cost_df = pd.DataFrame({"Amount": [variable_cost, d["rent"], d["expenses"], d["marketing"]]},
                           index=["Cost of goods sold", "Rent", "Other expenses", "Marketing"])
    st.bar_chart(cost_df)
    if r:
        st.subheader("Simulated performance")
        st.write(f'Median total revenue across simulated paths: **{money(r["median_revenue"])}**')
        st.write(f'Median monthly profit across simulated paths: **{money(r["median_monthly_profit"])}**')
    else:
        st.info("Run a simulation to see forecast-based analysis.")


# -------------------------- SIMULATION --------------------------

def simulation_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Simulation", "Compare possible business outcomes.")
    st.markdown('<div class="panel"><div class="panel-title">Simulation configuration</div><div class="muted">Adjust the number of trials and rerun the model.</div></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        runs = st.select_slider("Number of simulation runs", [100, 500, 1000, 2000, 5000, 10000], value=d["runs"], key="sim_runs")
    with c2:
        seed = st.number_input("Random seed", min_value=1, max_value=999999, value=42, step=1)
    if st.button("▶ Run simulation again", type="primary"):
        d["runs"] = int(runs)
        st.session_state.details = d
        with st.spinner("Simulating business paths..."):
            st.session_state.results = simulate_business(d, seed=int(seed))
        save_workspace()
        st.success("Simulation completed.")
        st.rerun()
    if not r:
        st.info("No simulation results yet. Complete Business Setup first.")
        if st.button("Go to Business Setup"):
            navigate("Setup")
        return
    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("Worst-case ending cash", money(r["worst"][-1]))
    c2.metric("Realistic ending cash", money(r["realistic"][-1]))
    c3.metric("Best-case ending cash", money(r["best"][-1]))
    cash_df = pd.DataFrame({
        "Worst case": r["worst"],
        "Realistic case": r["realistic"],
        "Best case": r["best"]
    }, index=range(d["months"] + 1))
    cash_df.index.name = "Month"
    st.subheader("Scenario cash flow")
    st.line_chart(cash_df, width="stretch")
    st.subheader("Simulation outcome distribution")
    paths = np.array(r["cash_paths"])
    final_cash = paths[:, -1]
    hist = pd.DataFrame({"Ending cash": final_cash})
    st.bar_chart(hist["Ending cash"].value_counts(bins=20).sort_index(), width="stretch")
    st.caption(f'{r["runs"]:,} simulated paths · {r["survived"]:,} stayed above zero cash · {r["failed"]:,} fell below zero cash.')


# -------------------------- RISK ANALYSIS --------------------------

def risk_analysis_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Risk", "Check the main financial risks.")
    if not r:
        st.warning("Run the business simulation to generate risk indicators.")
        if st.button("Go to Business Setup"):
            navigate("Setup")
        return
    prob = r["probability"]
    status, css = status_for(prob)
    st.markdown(f'<div class="hero"><div class="page-kicker">RISK SIGNAL</div><h2>{status}</h2><p>Estimated survival probability: {prob:.1f}% across {r["runs"]:,} simulated paths.</p></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Survival probability", f"{prob:.1f}%")
    c2.metric("Failure scenarios", f'{r["failed"]:,}')
    c3.metric("Worst-decile ending cash", money(r["worst"][-1]))
    monthly_cash = np.array(r["cash_paths"])
    first_breach = np.any(monthly_cash < 0, axis=1)
    breach_rate = float(first_breach.mean() * 100)
    st.subheader("Risk indicators")
    risk_rows = [
        ("Cash depletion risk", f"{breach_rate:.1f}% of paths", "High" if breach_rate >= 50 else "Moderate" if breach_rate >= 20 else "Lower"),
        ("Demand volatility", "Demand factor varies by model assumption", "Moderate"),
        ("Operating cost exposure", f'{money(d["rent"] + d["expenses"] + d["marketing"])} monthly fixed-cost inputs', "Review" if d["rent"] + d["expenses"] + d["marketing"] > d["investment"] * .15 else "Monitor"),
        ("Category cost assumption", f'{COGS_RATES[d["type"]]*100:.0f}% of revenue', "Model assumption"),
    ]
    st.dataframe(pd.DataFrame(risk_rows, columns=["Risk area", "Indicator", "Signal"]), width="stretch", hide_index=True)
    st.subheader("Cash balance paths")
    st.line_chart(pd.DataFrame({
        "Worst case": r["worst"],
        "Realistic case": r["realistic"],
        "Best case": r["best"]
    }, index=range(d["months"] + 1)))
    st.info("Risk indicators are generated from the assumptions in this illustrative simulation. Validate assumptions with actual business data before making financial decisions.")


# -------------------------- WHAT-IF --------------------------

def what_if_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("What-if", "Test changes to your business assumptions.")
    if not r:
        st.warning("Run the original simulation before testing alternatives.")
        if st.button("Go to Business Setup"):
            navigate("Setup")
        return
    with st.form("what_if_form"):
        st.subheader("Adjust business assumptions")
        a, b = st.columns(2)
        with a:
            price_delta = st.slider("Selling price change", -50, 100, 0, format="%d%%")
            customer_delta = st.slider("Customer demand change", -50, 100, 0, format="%d%%")
        with b:
            rent_delta = st.slider("Rent change", -50, 100, 0, format="%d%%")
            marketing_delta = st.slider("Marketing cost change", -50, 100, 0, format="%d%%")
        submitted = st.form_submit_button("Analyze alternative scenario", type="primary", width="stretch")
    if submitted:
        alt = dict(d)
        alt["price"] = max(1, int(d["price"] * (1 + price_delta / 100)))
        alt["customers"] = max(1, int(d["customers"] * (1 + customer_delta / 100)))
        alt["rent"] = max(0, int(d["rent"] * (1 + rent_delta / 100)))
        alt["marketing"] = max(0, int(d["marketing"] * (1 + marketing_delta / 100)))
        alt_result = simulate_business(alt, seed=42)
        delta = alt_result["probability"] - r["probability"]
        st.subheader("Scenario comparison")
        x, y, z = st.columns(3)
        x.metric("Original survival", f'{r["probability"]:.1f}%')
        y.metric("Alternative survival", f'{alt_result["probability"]:.1f}%', f"{delta:+.1f} pp")
        z.metric("Alternative ending cash", money(alt_result["median_cash"]))
        comp = pd.DataFrame({
            "Original": [r["probability"], r["median_cash"]],
            "Alternative": [alt_result["probability"], alt_result["median_cash"]]
        }, index=["Survival probability (%)", "Median ending cash (₹)"])
        st.bar_chart(comp)
        st.session_state.what_if_result = {
            "probability": alt_result["probability"],
            "median_cash": alt_result["median_cash"],
            "price_delta": price_delta,
            "customer_delta": customer_delta,
            "rent_delta": rent_delta,
            "marketing_delta": marketing_delta,
        }
        if delta > 0:
            st.success("The alternative assumptions improve the modelled survival probability.")
        elif delta < 0:
            st.warning("The alternative assumptions reduce the modelled survival probability.")
        else:
            st.info("The alternative assumptions do not change the modelled survival probability.")
    previous = st.session_state.get("what_if_result")
    if previous:
        st.caption("Last tested alternative scenario")
        st.write(previous)


# -------------------------- BREAK EVEN --------------------------

def break_even_page():
    d = st.session_state.details
    page_header("Break-even", "Find the sales needed to cover costs.")
    c1, c2 = st.columns(2)
    with c1:
        fixed = st.number_input("Monthly fixed costs (₹)", min_value=0, value=int(d["rent"] + d["expenses"] + d["marketing"]), step=1000)
        price = st.number_input("Selling price per customer (₹)", min_value=1, value=int(d["price"]), step=10)
    with c2:
        cogs_pct = st.slider("Variable cost percentage", 0, 95, int(COGS_RATES[d["type"]] * 100), format="%d%%")
        current_customers = st.number_input("Expected monthly customers", min_value=0, value=int(d["customers"]), step=50)
    contribution_per_unit = price * (1 - cogs_pct / 100)
    if contribution_per_unit <= 0:
        st.error("Variable cost percentage must be below 100%.")
        return
    break_even_customers = int(np.ceil(fixed / contribution_per_unit))
    break_even_revenue = break_even_customers * price
    expected_profit = current_customers * contribution_per_unit - fixed
    a, b, c = st.columns(3)
    a.metric("Break-even customers", f"{break_even_customers:,}")
    b.metric("Break-even revenue", money(break_even_revenue))
    c.metric("Estimated monthly profit", money(expected_profit))
    st.subheader("Break-even curve")
    volume = np.arange(0, max(break_even_customers, current_customers, 10) * 2 + 1, max(1, int(max(break_even_customers, current_customers, 10) / 30)))
    revenue = volume * price
    total_cost = fixed + volume * price * cogs_pct / 100
    chart = pd.DataFrame({
        "Revenue": revenue,
        "Total cost": total_cost,
    }, index=volume)
    chart.index.name = "Customers per month"
    st.line_chart(chart, width="stretch")
    if current_customers >= break_even_customers:
        st.success(f"Your expected demand is {current_customers - break_even_customers:,} customers above break-even.")
    else:
        st.warning(f"You need approximately {break_even_customers - current_customers:,} additional customers per month to break even.")


# -------------------------- REPORTS --------------------------

def reports_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Reports", "View and download your results.")
    st.subheader("Business report")
    report = {
        "Business name": d["name"],
        "Business category": d["type"],
        "Initial investment (INR)": d["investment"],
        "Selling price (INR)": d["price"],
        "Expected monthly customers": d["customers"],
        "Monthly rent (INR)": d["rent"],
        "Other monthly expenses (INR)": d["expenses"],
        "Monthly marketing (INR)": d["marketing"],
        "Forecast months": d["months"],
        "Simulation runs": d["runs"],
    }
    if r:
        report.update({
            "Survival probability (%)": round(r["probability"], 2),
            "Median total revenue (INR)": round(r["median_revenue"], 2),
            "Median monthly profit (INR)": round(r["median_monthly_profit"], 2),
            "Median ending cash (INR)": round(r["median_cash"], 2),
            "Successful scenarios": r["survived"],
            "Failed scenarios": r["failed"],
        })
    # Keep the original values (including numbers) for CSV export.
    report_df = pd.DataFrame(list(report.items()), columns=["Metric", "Value"])

    # Streamlit's Arrow serializer requires a consistent column type.
    # The report contains both text and numeric values, so use a string-only
    # copy for display while retaining the original report_df for downloading.
    report_display_df = report_df.copy()
    report_display_df["Value"] = report_display_df["Value"].astype(str)
    st.dataframe(report_display_df, width="stretch", hide_index=True)
    st.download_button(
        "⬇ Download business summary (CSV)",
        report_df.to_csv(index=False).encode("utf-8"),
        file_name="crashtest_ai_business_summary.csv",
        mime="text/csv",
        width="stretch"
    )
    if r:
        monthly = pd.DataFrame({
            "Month": range(1, d["months"] + 1),
            "Revenue (INR)": r["monthly_revenue"],
            "Profit (INR)": r["monthly_profit"],
            "Operating cost (INR)": r["monthly_cost"],
        })
        st.download_button(
            "⬇ Download monthly forecast (CSV)",
            monthly.to_csv(index=False).encode("utf-8"),
            file_name="crashtest_ai_monthly_forecast.csv",
            mime="text/csv",
            width="stretch"
        )
    else:
        st.info("Run a simulation to include forecast metrics in your report.")


# -------------------------- SIDEBAR & ROUTING --------------------------

def main():
    # Show login/register screen until the user signs in.
    if not st.session_state.logged_in:
        auth_page()
        return

    # Refresh results created by an older simulation model.
    current_results = st.session_state.results
    if (
        current_results
        and current_results.get("model_version") != MODEL_VERSION
    ):
        with st.spinner("Updating business simulation model..."):
            st.session_state.results = simulate_business(
                st.session_state.details,
                seed=42
            )
        save_workspace()

    # Apply requested navigation BEFORE creating the radio widget.
    pending = st.session_state.get("page_to_set")
    if pending in NAV_ITEMS:
        st.session_state.page_choice = pending
        st.session_state.page_to_set = None

    # Sidebar navigation.
    with st.sidebar:
        st.markdown("""
        <div style="display:flex;align-items:center;gap:12px;margin:4px 0 24px 0">
          <div style="background:#725DE5;border-radius:12px;padding:10px;font-size:22px">📊</div>
          <div><div class="brand-title">CRASHTEST AI</div><div class="brand-sub">BUSINESS INTELLIGENCE</div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="small-stat">MAIN MENU</div>', unsafe_allow_html=True)
        selected = st.radio(
            "Main menu",
            NAV_ITEMS,
            key="page_choice",
            label_visibility="collapsed"
        )

        st.divider()
        st.markdown('<div class="small-stat">BUSINESS PROFILE</div>', unsafe_allow_html=True)
        st.write(f'🏢 {st.session_state.details["name"]}')
        st.write(f'📁 {st.session_state.details["type"]}')

        st.divider()
        if st.button("＋ START NEW ANALYSIS", width="stretch"):
            st.session_state.details = default_details()
            st.session_state.results = None
            st.session_state.onboarding_step = 0
            st.session_state.page_to_set = "Setup"
            save_workspace()
            st.rerun()

        if st.button("↻ Edit business profile", width="stretch"):
            st.session_state.onboarding_step = 0
            st.session_state.page_to_set = "Setup"
            st.rerun()

        st.divider()
        st.caption(f'Signed in: {st.session_state.email}')
        if st.button("Log out", width="stretch"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

    # Display the selected page.
    if selected == "Overview":
        overview_page()
    elif selected == "Setup":
        onboarding_page()
    elif selected == "Analysis":
        business_analysis_page()
    elif selected == "Simulation":
        simulation_page()
    elif selected == "Risk":
        risk_analysis_page()
    elif selected == "What-if":
        what_if_page()
    elif selected == "Break-even":
        break_even_page()
    elif selected == "Reports":
        reports_page()


if __name__ == "__main__":
    main()
