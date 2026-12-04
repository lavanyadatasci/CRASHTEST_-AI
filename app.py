import streamlit as st
import numpy as np
import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.exc import IntegrityError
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

BUSINESS_CATEGORIES = [
    "Cafe", "Restaurant", "Retail", "Technology", "Service", "Other"
]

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

/* Hint (placeholder) text vs. values the user actually entered */
.stTextInput input::placeholder,
.stNumberInput input::placeholder,
.stTextArea textarea::placeholder,
[data-baseweb="select"] input::placeholder {
    color: #7C86A6 !important;
    opacity: 1 !important;
    font-style: italic;
    font-weight: 400;
}
.stTextInput input:not(:placeholder-shown),
.stNumberInput input:not(:placeholder-shown) {
    color: #8CF2C0 !important;
    font-weight: 700 !important;
    font-style: normal;
}
.input-legend { text-align:center; font-size:12px; color:#AAB2C8; margin:2px 0 10px 0; }
.input-legend .hint { color:#7C86A6; font-style:italic; }
.input-legend .val { color:#8CF2C0; font-weight:700; }

/* Radio choices: always visible, selected option highlighted */
div[role="radiogroup"] label p { color: #F4F5FA !important; font-size: 15px; }
div[role="radiogroup"] label[data-baseweb="radio"] {
    background: #202536; border: 1px solid #414960; border-radius: 10px;
    padding: 6px 14px; margin-right: 6px;
}
div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) {
    border-color: #8CF2C0; background: #1F3B33;
}
div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) p {
    color: #8CF2C0 !important; font-weight: 700;
}

/* Keep input boxes dark even when focused (typed text stays readable) */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="input"] input {
    background-color: #202536 !important;
}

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
    """No pre-filled business assumptions: users must enter their own data."""
    return {
        "name": "",
        "type": "",
        "location": "",
        "investment": None,
        "working_capital": None,
        "price": None,
        "customers": None,
        "cogs_pct": None,
        "rent": None,
        "salary": None,
        "expenses": None,
        "marketing": None,
        "months": None,
        "runs": 1000,
        "demand_volatility_pct": None,
        "monthly_growth_pct": None,
        "cost_inflation_pct": None,
        "downturn_probability_pct": None,
        "downturn_drop_min_pct": None,
        "downturn_drop_max_pct": None,
        "downturn_duration_min": None,
        "downturn_duration_max": None,
        "emergency_probability_pct": None,
        "emergency_min": None,
        "emergency_max": None,
        "rent_shock_probability_pct": None,
        "rent_increase_pct": None,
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
        stored_details = json.loads(row["details"]) or {}
        if not isinstance(stored_details, dict):
            return default_details(), None

        # Migrate older workspaces safely. Older versions may have stored
        # the business category as "category" instead of "type", or may
        # not contain fields introduced in a later version.
        details = default_details()
        details.update(stored_details)
        if not details.get("type"):
            details["type"] = stored_details.get("category", "")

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


# -------------------------- INPUT VALIDATION --------------------------

def validate_business_details(details):
    """Validate all user-entered assumptions before running Monte Carlo."""
    if not isinstance(details, dict):
        return False, "Business details are missing."

    required = [
        "investment", "working_capital", "price", "customers", "cogs_pct",
        "rent", "salary", "expenses", "marketing", "months", "runs",
        "demand_volatility_pct", "monthly_growth_pct", "cost_inflation_pct",
        "downturn_probability_pct", "downturn_drop_min_pct",
        "downturn_drop_max_pct", "downturn_duration_min",
        "downturn_duration_max", "emergency_probability_pct",
        "emergency_min", "emergency_max", "rent_shock_probability_pct",
        "rent_increase_pct"
    ]

    missing = [key for key in required if details.get(key) is None]
    if missing:
        return False, "Please complete every financial and risk input before running the assessment."

    try:
        values = {key: float(details[key]) for key in required}
    except (TypeError, ValueError):
        return False, "All financial and risk inputs must be valid numbers."

    if not all(np.isfinite(value) for value in values.values()):
        return False, "Inputs must contain finite numbers only."

    non_negative = [
        "investment", "working_capital", "price", "customers", "rent",
        "salary", "expenses", "marketing", "demand_volatility_pct",
        "cost_inflation_pct", "downturn_drop_min_pct",
        "downturn_drop_max_pct", "emergency_min", "emergency_max",
        "rent_increase_pct"
    ]
    if any(values[key] < 0 for key in non_negative):
        return False, "Financial amounts and non-negative percentages cannot be below zero."

    if values["price"] <= 0:
        return False, "Average selling price must be greater than zero."
    if values["working_capital"] <= 0:
        return False, "Working capital must be greater than zero."
    if not 0 <= values["cogs_pct"] < 100:
        return False, "Direct variable cost must be between 0% and 99.99%."
    if values["monthly_growth_pct"] <= -100:
        return False, "Monthly customer growth must be greater than -100%."
    if not 0 <= values["cost_inflation_pct"] <= 100:
        return False, "Monthly cost inflation must be between 0% and 100%."
    if values["demand_volatility_pct"] > 300:
        return False, "Demand volatility above 300% is not supported; check your estimate."

    probability_fields = [
        "downturn_probability_pct", "emergency_probability_pct",
        "rent_shock_probability_pct"
    ]
    if any(not 0 <= values[key] <= 100 for key in probability_fields):
        return False, "Risk probabilities must be between 0% and 100%."

    if values["downturn_drop_min_pct"] > 100 or values["downturn_drop_max_pct"] > 100:
        return False, "Downturn demand drops cannot exceed 100%."
    if values["downturn_drop_min_pct"] > values["downturn_drop_max_pct"]:
        return False, "Minimum downturn drop cannot exceed maximum downturn drop."
    if values["emergency_min"] > values["emergency_max"]:
        return False, "Minimum unexpected expense cannot exceed maximum expense."
    if values["downturn_duration_min"] < 1 or values["downturn_duration_max"] < 1:
        return False, "Downturn duration must be at least one month."
    if values["downturn_duration_min"] > values["downturn_duration_max"]:
        return False, "Minimum downturn duration cannot exceed maximum duration."

    if int(values["months"]) not in [3, 6, 12, 18, 24, 36, 60]:
        return False, "Choose a supported forecast period."
    if int(values["runs"]) not in [100, 500, 1000, 2000, 5000, 10000]:
        return False, "Choose a supported number of Monte Carlo runs."

    return True, "Inputs validated successfully."


# -------------------------- SIMULATION ENGINE --------------------------

MODEL_VERSION = 4


def simulate_business(details, seed=None):
    """
    Monte Carlo simulation using startup-specific user inputs.

    All financial values and risk parameters come from the assessment form.
    The model's probability outputs describe simulated scenarios, not
    guaranteed real-world startup success.

    Raises ValueError if any required input is missing or invalid, so callers
    never hit a raw float(None) TypeError.
    """

    valid, message = validate_business_details(details)
    if not valid:
        raise ValueError(message)

    rng = np.random.default_rng(seed)

    runs = int(details["runs"])
    months = int(details["months"])
    month_no = np.arange(1, months + 1)

    # 1. Read the startup's submitted values
    starting_cash = float(details["working_capital"])
    price = float(details["price"])
    customers = float(details["customers"])
    cogs_rate = float(details["cogs_pct"]) / 100

    rent = float(details["rent"])
    salary = float(details["salary"])
    expenses = float(details["expenses"])
    marketing = float(details["marketing"])

    demand_volatility = float(details["demand_volatility_pct"]) / 100
    monthly_growth = float(details["monthly_growth_pct"]) / 100
    inflation = float(details["cost_inflation_pct"]) / 100

    downturn_probability = float(details["downturn_probability_pct"]) / 100
    downturn_min = float(details["downturn_drop_min_pct"]) / 100
    downturn_max = float(details["downturn_drop_max_pct"]) / 100
    downturn_duration_min = int(details["downturn_duration_min"])
    downturn_duration_max = int(details["downturn_duration_max"])

    emergency_probability = float(details["emergency_probability_pct"]) / 100
    emergency_min = float(details["emergency_min"])
    emergency_max = float(details["emergency_max"])

    rent_shock_probability = float(details["rent_shock_probability_pct"]) / 100
    rent_increase = float(details["rent_increase_pct"]) / 100

    # 2. Simulate monthly customer demand
    # Each row represents one possible future for the startup.
    demand_noise = rng.normal(
        loc=0,
        scale=demand_volatility,
        size=(runs, months)
    )

    growth_factor = np.power(1 + monthly_growth, month_no)

    customer_paths = (
        customers
        * growth_factor[None, :]
        * (1 + demand_noise)
    )

    customer_paths = np.maximum(customer_paths, 0)

    # 3. Simulate market downturns
    downturn_multiplier = np.ones((runs, months))

    downturn_flags = rng.random(runs) < downturn_probability

    for i in np.where(downturn_flags)[0]:

        start = int(rng.integers(0, months))

        duration = int(
            rng.integers(
                downturn_duration_min,
                downturn_duration_max + 1
            )
        )

        end = min(months, start + duration)

        drop = rng.uniform(downturn_min, downturn_max)

        downturn_multiplier[i, start:end] = 1 - drop

    customer_paths *= downturn_multiplier

    # 4. Calculate revenue and variable costs
    revenue = customer_paths * price
    variable_cost = revenue * cogs_rate

    # 5. Simulate monthly operating costs
    inflation_multiplier = np.power(
        1 + inflation,
        month_no
    )[None, :]

    fixed_monthly_cost = rent + salary + expenses + marketing

    fixed_cost = np.broadcast_to(
        fixed_monthly_cost * inflation_multiplier,
        (runs, months)
    ).copy()

    # 6. Simulate rent increases
    rent_paths = np.full((runs, months), rent, dtype=float)

    rent_flags = rng.random(runs) < rent_shock_probability
    rent_shock_months = rng.integers(0, months, runs)

    for i in np.where(rent_flags)[0]:

        start = rent_shock_months[i]

        rent_paths[i, start:] *= (1 + rent_increase)

    fixed_cost += (rent_paths - rent) * inflation_multiplier

    # 7. Simulate unexpected expenses
    emergency_flags = (
        rng.random((runs, months)) < emergency_probability
    )

    emergency_amounts = rng.uniform(
        emergency_min,
        emergency_max,
        size=(runs, months)
    )

    emergency_cost = emergency_flags * emergency_amounts

    # 8. Calculate profit and cash balance
    total_cost = variable_cost + fixed_cost + emergency_cost

    profit = revenue - total_cost

    cumulative_profit = np.cumsum(profit, axis=1)

    cash_paths = np.column_stack([
        np.full(runs, starting_cash),
        starting_cash + cumulative_profit
    ])

    # 9. Calculate Monte Carlo outcome probabilities
    survival_flags = np.all(cash_paths >= 0, axis=1)

    profitable_flags = cumulative_profit[:, -1] > 0

    break_even_flags = np.any(cumulative_profit >= 0, axis=1)

    survived = int(np.sum(survival_flags))
    failed = runs - survived

    survival_probability = float(np.mean(survival_flags) * 100)
    failure_probability = float(np.mean(~survival_flags) * 100)

    profitability_probability = float(
        np.mean(profitable_flags) * 100
    )

    break_even_probability = float(
        np.mean(break_even_flags) * 100
    )

    # 10. Calculate a 95% Wilson confidence interval
    # This represents Monte Carlo sampling uncertainty only.
    p = survived / runs
    z = 1.96

    denominator = 1 + (z ** 2 / runs)

    centre = (
        p + (z ** 2 / (2 * runs))
    ) / denominator

    margin = (
        z
        * np.sqrt(
            (p * (1 - p) / runs)
            + (z ** 2 / (4 * runs ** 2))
        )
        / denominator
    )

    confidence_low = max(0, (centre - margin) * 100)
    confidence_high = min(100, (centre + margin) * 100)

    # 11. Select ending-cash scenarios
    final_cash = cash_paths[:, -1]

    worst = np.percentile(cash_paths, 10, axis=0)
    realistic = np.percentile(cash_paths, 50, axis=0)
    best = np.percentile(cash_paths, 90, axis=0)

    # 12. Return results for the dashboard
    return {
        "model_version": MODEL_VERSION,

        "probability": survival_probability,
        "failure_probability": failure_probability,
        "profitability_probability": profitability_probability,
        "break_even_probability": break_even_probability,

        "confidence_low": float(confidence_low),
        "confidence_high": float(confidence_high),

        "survived": survived,
        "failed": failed,

        "median_cash": float(np.median(final_cash)),
        "median_revenue": float(
            np.median(np.sum(revenue, axis=1))
        ),

        "median_monthly_profit": float(
            np.median(np.mean(profit, axis=1))
        ),

        "median_total_profit": float(
            np.median(cumulative_profit[:, -1])
        ),

        "worst": worst.tolist(),
        "realistic": realistic.tolist(),
        "best": best.tolist(),

        "monthly_revenue": np.median(revenue, axis=0).tolist(),
        "monthly_profit": np.median(profit, axis=0).tolist(),
        "monthly_cost": np.median(total_cost, axis=0).tolist(),

        "cash_paths": cash_paths.tolist(),
        "profit_paths": profit.tolist(),
        "revenue_paths": revenue.tolist(),

        "months": months,
        "runs": runs,
        "starting_cash": starting_cash,

        "downturn_scenarios": int(np.sum(downturn_flags)),
        "median_total_cost": float(np.median(np.sum(total_cost, axis=1))),
        "median_ending_cash": float(np.median(final_cash)),
        "survival_definition": "Cash balance remains at or above zero at every month-end."
    }


# -------------------------- DISPLAY HELPERS --------------------------
def money(value):
    try:
        return f"₹{float(value):,.2f}"
    except (TypeError, ValueError):
        return "—"


def status_for(_share):
    # Neutral label: no arbitrary health thresholds are applied.
    return "Scenario result", "status-pill"


def _int_or_none(value):
    """Return int(value), or None if the value is missing/invalid."""
    try:
        return None if value is None else int(value)
    except (TypeError, ValueError):
        return None


def _float_or_none(value):
    """Return float(value), or None if the value is missing/invalid."""
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None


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

MONTH_OPTIONS = [3, 6, 12, 18, 24, 36, 60]
RUN_OPTIONS = [100, 500, 1000, 2000, 5000, 10000]

S_PROFILE = "Business profile"
S_REVENUE = "Revenue and operating costs"
S_DEMAND = "Demand and cost behaviour"
S_DOWN = "Market downturn risk"
S_EMERG = "Unexpected expense risk"


def _text_q(key, section, label, hint, help_text=None):
    return {"key": key, "section": section, "label": label, "kind": "text", "hint": hint, "help": help_text}


def _choice_q(key, section, label, options, fmt=str, help_text=None):
    return {"key": key, "section": section, "label": label, "kind": "choice",
            "options": options, "fmt": fmt, "help": help_text}


def _num_q(key, section, label, lo, hi, hint, whole=False, help_text=None):
    return {"key": key, "section": section, "label": label, "kind": "number",
            "lo": lo, "hi": hi, "hint": hint, "whole": whole, "help": help_text}


# Questions are grouped into one page per section, in this order.
SETUP_QUESTIONS = [
    _text_q("name", S_PROFILE, "What is your startup / business name?", "Your business name"),
    _choice_q("type", S_PROFILE, "Select your business category", BUSINESS_CATEGORIES),
    _text_q("location", S_PROFILE, "Where is the business located?", "City, state"),
    _num_q("investment", S_PROFILE, "Total startup investment (₹)", 0, None, "e.g. 500000"),
    _num_q("working_capital", S_PROFILE, "Cash available for operations (₹)", 0, None, "e.g. 200000",
           help_text="Money you can use to run the business. Must be greater than zero."),
    _choice_q("months", S_PROFILE, "Select the forecast period", MONTH_OPTIONS, fmt=lambda m: f"{m} months"),

    _num_q("price", S_REVENUE, "Average selling price per customer / sale (₹)", 0, None, "e.g. 250"),
    _num_q("customers", S_REVENUE, "Expected customers / sales per month", 0, None, "e.g. 1200"),
    _num_q("cogs_pct", S_REVENUE, "Direct variable cost (% of revenue)", 0, 99.99, "e.g. 35",
           help_text="Cost that rises with each sale (ingredients, materials, packaging). 0 to 99.99."),
    _num_q("rent", S_REVENUE, "Monthly rent (₹)", 0, None, "e.g. 30000"),
    _num_q("salary", S_REVENUE, "Monthly employee salaries (₹)", 0, None, "e.g. 60000"),
    _num_q("expenses", S_REVENUE, "Other monthly operating expenses (₹)", 0, None, "e.g. 15000"),
    _num_q("marketing", S_REVENUE, "Monthly marketing spend (₹)", 0, None, "e.g. 10000"),

    _num_q("demand_volatility_pct", S_DEMAND, "Monthly demand variation / volatility (%)", 0, 300, "e.g. based on your sales variation",
           help_text="How much monthly customer numbers typically swing up or down."),
    _num_q("monthly_growth_pct", S_DEMAND, "Expected monthly customer growth (%)", -99, None, "Can be negative"),
    _num_q("cost_inflation_pct", S_DEMAND, "Expected monthly operating-cost inflation (%)", 0, 100, "e.g. 0.5"),
    _choice_q("runs", S_DEMAND, "Number of simulation runs", RUN_OPTIONS, fmt=lambda r: f"{r:,}",
              help_text="Runs control calculation volume, not your business assumptions. 1,000 is a good start."),

    _num_q("downturn_probability_pct", S_DOWN, "Chance of a market downturn during the forecast (%)", 0, 100, "0 to 100"),
    _num_q("downturn_drop_min_pct", S_DOWN, "Minimum customer-demand drop during a downturn (%)", 0, 100, "0 to 100"),
    _num_q("downturn_drop_max_pct", S_DOWN, "Maximum customer-demand drop during a downturn (%)", 0, 100, "0 to 100"),
    _num_q("downturn_duration_min", S_DOWN, "Minimum downturn duration (months)", 1, None, "whole number", whole=True),
    _num_q("downturn_duration_max", S_DOWN, "Maximum downturn duration (months)", 1, None, "whole number", whole=True),
    _num_q("rent_shock_probability_pct", S_DOWN, "Chance of a rent increase during the forecast (%)", 0, 100, "0 to 100"),
    _num_q("rent_increase_pct", S_DOWN, "Rent increase if it happens (%)", 0, 100, "0 to 100"),

    _num_q("emergency_probability_pct", S_EMERG, "Chance of an unexpected expense in any month (%)", 0, 100, "0 to 100"),
    _num_q("emergency_min", S_EMERG, "Minimum unexpected expense (₹)", 0, None, "e.g. 2000"),
    _num_q("emergency_max", S_EMERG, "Maximum unexpected expense (₹)", 0, None, "e.g. 20000"),
]


def _fmt_number(value):
    """Show a saved number as plain text (50000, not 50000.0)."""
    if value is None:
        return ""
    try:
        f = float(value)
    except (TypeError, ValueError):
        return ""
    return str(int(f)) if f == int(f) else str(f)


def _parse_number(text):
    """Text -> float. Returns None for empty text; raises ValueError if invalid.
    Accepts commas, spaces, ₹ and % so '2,00,000' or '₹ 50,000' both work."""
    if text is None:
        return None
    cleaned = str(text).strip().replace(",", "").replace("₹", "").replace("%", "").replace(" ", "")
    if cleaned == "":
        return None
    number = float(cleaned)
    if not np.isfinite(number):
        raise ValueError("not finite")
    return number


def _check_answer(q, widget_value, details):
    """Validate one answer. Returns (value, error_message_or_None)."""
    kind, key = q["kind"], q["key"]

    if kind == "text":
        value = (widget_value or "").strip()
        if not value:
            return None, "Please type your answer."
        return value, None

    if kind == "choice":
        if widget_value is None:
            return None, "Please select one option."
        return widget_value, None

    # number
    try:
        number = _parse_number(widget_value)
    except ValueError:
        return None, f"'{widget_value}' is not a valid number."
    if number is None:
        return None, "Please type a number."
    if q["whole"] and number != int(number):
        return None, "Please enter a whole number."
    if q["lo"] is not None and number < q["lo"]:
        return None, f"The value must be at least {q['lo']:g}."
    if q["hi"] is not None and number > q["hi"]:
        return None, f"The value must be at most {q['hi']:g}."
    value = int(number) if q["whole"] else number

    # Rules that depend on an earlier answer
    if key == "working_capital" and value <= 0:
        return None, "Cash available for operations must be greater than zero."
    if key == "price" and value <= 0:
        return None, "Average selling price must be greater than zero."
    earlier = details.get("downturn_drop_min_pct")
    if key == "downturn_drop_max_pct" and earlier is not None and value < earlier:
        return None, f"Maximum drop cannot be below the minimum you entered ({_fmt_number(earlier)}%)."
    earlier = details.get("downturn_duration_min")
    if key == "downturn_duration_max" and earlier is not None and value < earlier:
        return None, f"Maximum duration cannot be below the minimum you entered ({_fmt_number(earlier)} months)."
    earlier = details.get("emergency_min")
    if key == "emergency_max" and earlier is not None and value < earlier:
        return None, f"Maximum expense cannot be below the minimum you entered (₹{_fmt_number(earlier)})."
    return value, None


# How much one press of - or + changes each number.
STEP_SIZES = {
    "investment": 10000, "working_capital": 10000, "price": 10, "customers": 50,
    "rent": 1000, "salary": 1000, "expenses": 1000, "marketing": 1000,
    "emergency_min": 500, "emergency_max": 500, "cost_inflation_pct": 0.1,
}


def _render_question(q, details):
    saved = details.get(q["key"])
    if q["kind"] == "choice":
        options = q["options"]
        index = options.index(saved) if saved in options else None
        return st.radio(q["label"], options, index=index, format_func=q["fmt"],
                        horizontal=True, help=q.get("help"))
    if q["kind"] == "text":
        return st.text_input(q["label"], value=saved or "", placeholder=q["hint"],
                             help=q.get("help"))

    # Number box with - and + buttons. Typing a value also works.
    cast = int if q["whole"] else float
    return st.number_input(
        q["label"],
        min_value=None if q["lo"] is None else cast(q["lo"]),
        max_value=None if q["hi"] is None else cast(q["hi"]),
        value=None if saved is None else cast(saved),
        step=cast(STEP_SIZES.get(q["key"], 1)),
        format="%d" if q["whole"] else "%.2f",
        placeholder=q["hint"],
        help=q.get("help"),
    )


def onboarding_page():
    details = st.session_state.details
    sections = list(dict.fromkeys(q["section"] for q in SETUP_QUESTIONS))
    total = len(sections)
    step = max(0, min(st.session_state.get("onboarding_step", 0), total - 1))
    section = sections[step]
    questions = [q for q in SETUP_QUESTIONS if q["section"] == section]
    last = step == total - 1

    page_header("Startup Assessment", "Fill in the details, then press Next. No business values are pre-filled.")
    st.progress((step + 1) / total)
    st.caption(f"Page {step + 1} of {total}")

    answers = {}
    with st.form(f"setup_page_{step}", enter_to_submit=False):
        st.subheader(section)
        for q in questions:
            answers[q["key"]] = _render_question(q, details)

        st.divider()
        back_col, next_col = st.columns(2)
        go_back = False
        if step > 0:
            go_back = back_col.form_submit_button("← Back", width="stretch")
        go_next = next_col.form_submit_button(
            "Save details and run assessment" if last else "Next →",
            type="primary", width="stretch")

    if not (go_back or go_next):
        return

    # Check every answer on this page.
    merged = dict(details)
    errors = []
    for q in questions:
        value, error = _check_answer(q, answers[q["key"]], merged)
        if error:
            errors.append(f"**{q['label']}**: {error}")
        else:
            merged[q["key"]] = value

    # Back: keep the valid answers and go to the previous page.
    if go_back:
        st.session_state.details = merged
        st.session_state.onboarding_step = step - 1
        st.rerun()

    if errors:
        st.error("Please correct these fields:\n\n- " + "\n- ".join(errors))
        return

    st.session_state.details = merged

    if not last:
        st.session_state.onboarding_step = step + 1
        st.rerun()

    # Last page: validate everything and run the simulation.
    valid, message = validate_business_details(merged)
    if not valid:
        st.error(message)
        return

    try:
        with st.spinner("Running scenarios from your entered inputs..."):
            results = simulate_business(merged)
    except ValueError as exc:
        st.error(str(exc))
        return

    st.session_state.results = results
    st.session_state.onboarding_step = 0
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
    c1.metric("🎯 Simulated survival share", f'{r["probability"]:.1f}%', help="Percentage of modelled scenarios that stayed at or above zero cash under the inputs you entered. This is not a real-world startup success probability.")
    c2.metric("💰 Forecast revenue", money(r["median_revenue"]), help="Median total revenue across simulation paths.")
    c3.metric("📈 Average monthly profit", money(r["median_monthly_profit"]))
    c4.metric("🏦 Projected end cash", money(r["median_cash"]), help="Median ending cash in the model.")
    st.caption(
        f'Monte Carlo: {r["runs"]:,} simulated futures · '
        f'Survival share: {r["probability"]:.1f}% · '
        f'95% sampling interval: {r["confidence_low"]:.1f}%–{r["confidence_high"]:.1f}%. '
        'This interval measures simulation sampling uncertainty, not real-world forecast accuracy.'
    )

    months = int(d["months"])
    left, right = st.columns([1.8, 1])
    with left:
        st.markdown('<div class="panel"><div class="panel-title">Cash flow outlook</div><div class="muted">Best, realistic and worst simulated cash paths</div></div>', unsafe_allow_html=True)
        cash_df = pd.DataFrame({
            "Worst case": r["worst"],
            "Realistic case": r["realistic"],
            "Best case": r["best"],
        }, index=range(months + 1))
        cash_df.index.name = "Month"
        st.line_chart(cash_df, width="stretch")
    with right:
        st.markdown('<div class="panel"><div class="panel-title">Business health score</div><div class="muted">Estimated probability of staying above zero cash</div></div>', unsafe_allow_html=True)
        st.metric("Health score", f'{r["probability"]:.1f}/100')
        st.progress(min(max(r["probability"] / 100, 0.0), 1.0))
        st.caption("Model-based indicator, not a guarantee of actual business performance.")
        st.metric("Successful scenarios", f'{r["survived"]:,}')
        st.metric("Failed scenarios", f'{r["failed"]:,}')

    st.subheader("Monthly performance snapshot")
    monthly = pd.DataFrame({
        "Revenue": r["monthly_revenue"],
        "Profit": r["monthly_profit"],
        "Operating cost": r["monthly_cost"],
    }, index=range(1, months + 1))
    monthly.index.name = "Month"
    st.area_chart(monthly[["Revenue", "Operating cost"]], width="stretch")
    st.dataframe(monthly.style.format("₹{:,.0f}"), width="stretch")


# -------------------------- BUSINESS ANALYSIS --------------------------

def business_analysis_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Analysis", "Review revenue, costs and profit.")
    monthly_revenue = d["customers"] * d["price"]
    variable_cost = monthly_revenue * (d["cogs_pct"] / 100)
    fixed_cost = d["rent"] + d["salary"] + d["expenses"] + d["marketing"]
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
        st.write("**User-provided cost inputs**")
        st.write(f'Direct variable cost: **{d["cogs_pct"]:.1f}% of revenue**')
        st.write(f'Fixed monthly costs: **{money(fixed_cost)}**')
        st.write(f'Variable monthly costs: **{money(variable_cost)}**')
        st.markdown('</div>', unsafe_allow_html=True)
    st.subheader("Monthly revenue and cost composition")
    cost_df = pd.DataFrame({"Amount": [variable_cost, d["rent"], d["salary"], d["expenses"], d["marketing"]]},
                           index=["Variable costs", "Rent", "Salaries", "Other expenses", "Marketing"])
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
        runs = st.select_slider("Number of simulation runs", [100, 500, 1000, 2000, 5000, 10000], value=int(d["runs"]), key="sim_runs")
    with c2:
        seed = st.number_input("Random seed", min_value=1, max_value=999999, value=42, step=1)
    if st.button("▶ Run simulation again", type="primary"):
        d = dict(d)
        d["runs"] = int(runs)
        try:
            with st.spinner("Simulating business paths..."):
                new_results = simulate_business(d, seed=int(seed))
        except ValueError as exc:
            st.error(str(exc))
        else:
            st.session_state.details = d
            st.session_state.results = new_results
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
    }, index=range(int(d["months"]) + 1))
    cash_df.index.name = "Month"
    st.subheader("Scenario cash flow")
    st.line_chart(cash_df, width="stretch")
    st.subheader("Simulation outcome distribution")
    paths = np.array(r["cash_paths"])
    final_cash = paths[:, -1]
    hist = pd.DataFrame({"Ending cash": final_cash})
    dist = hist["Ending cash"].value_counts(bins=20).sort_index()
    dist.index = [f"{interval.left:,.0f}" for interval in dist.index]
    st.bar_chart(dist, width="stretch")
    st.caption(f'{r["runs"]:,} simulated paths · {r["survived"]:,} stayed above zero cash · {r["failed"]:,} fell below zero cash.')


# -------------------------- RISK ANALYSIS --------------------------

def risk_analysis_page():
    d, r = st.session_state.details, st.session_state.results
    page_header("Risk", "Review risks under the scenario inputs you supplied.")
    if not r:
        st.warning("Run the business simulation to generate risk indicators.")
        if st.button("Go to Business Setup"):
            navigate("Setup")
        return
    prob = r["probability"]
    status, css = status_for(prob)
    st.markdown(f'<div class="hero"><div class="page-kicker">RISK SIGNAL</div><h2>{status}</h2><p>Simulated survival share: {prob:.1f}% across {r["runs"]:,} paths. This result depends on the inputs you supplied and is not a real-world prediction.</p></div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Simulated survival share", f"{prob:.1f}%")
    c2.metric("Failure scenarios", f'{r["failed"]:,}')
    c3.metric("Worst-decile ending cash", money(r["worst"][-1]))
    monthly_cash = np.array(r["cash_paths"])
    first_breach = np.any(monthly_cash < 0, axis=1)
    breach_rate = float(first_breach.mean() * 100)
    st.subheader("Risk indicators")
    risk_rows = [
        ("Cash depletion risk", f"{breach_rate:.1f}% of paths", "High" if breach_rate >= 50 else "Moderate" if breach_rate >= 20 else "Lower"),
        ("Demand volatility", "Demand factor varies by model assumption", "Moderate"),
        ("Operating cost exposure", f'{money(d["rent"] + d["salary"] + d["expenses"] + d["marketing"])} monthly fixed-cost inputs', "User input"),
        ("Direct variable cost", f'{d["cogs_pct"]:.1f}% of revenue', "User input"),
    ]
    st.dataframe(pd.DataFrame(risk_rows, columns=["Risk area", "Indicator", "Signal"]), width="stretch", hide_index=True)
    st.subheader("Cash balance paths")
    st.line_chart(pd.DataFrame({
        "Worst case": r["worst"],
        "Realistic case": r["realistic"],
        "Best case": r["best"]
    }, index=range(int(d["months"]) + 1)))
    st.info("Risk indicators are generated from the values you entered. The simulation does not prove the real-world probability of startup success; validate inputs with reliable market and operating data.")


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
        alt["price"] = max(0.01, float(d["price"]) * (1 + price_delta / 100))
        alt["customers"] = max(0.0, float(d["customers"]) * (1 + customer_delta / 100))
        alt["rent"] = max(0.0, float(d["rent"]) * (1 + rent_delta / 100))
        alt["marketing"] = max(0.0, float(d["marketing"]) * (1 + marketing_delta / 100))
        try:
            alt_result = simulate_business(alt, seed=42)
        except ValueError as exc:
            st.error(str(exc))
            return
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
        fixed = st.number_input("Monthly fixed costs (₹)", min_value=0, value=int(d["rent"] + d["salary"] + d["expenses"] + d["marketing"]), step=1000)
        price = st.number_input("Selling price per customer (₹)", min_value=1, value=max(1, int(d["price"])), step=10)
    with c2:
        cogs_pct = st.slider("Variable cost percentage", 0, 95, min(95, max(0, int(d["cogs_pct"]))), format="%d%%")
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
        "Business location": d["location"],
        "Working capital (INR)": d["working_capital"],
        "Direct variable cost (%)": d["cogs_pct"],
        "Monthly rent (INR)": d["rent"],
        "Monthly salaries (INR)": d["salary"],
        "Other monthly expenses (INR)": d["expenses"],
        "Monthly marketing (INR)": d["marketing"],
        "Forecast months": d["months"],
        "Simulation runs": d["runs"],
        "Demand volatility (%)": d["demand_volatility_pct"],
        "Monthly customer growth (%)": d["monthly_growth_pct"],
        "Monthly cost inflation (%)": d["cost_inflation_pct"],
        "Downturn probability (%)": d["downturn_probability_pct"],
        "Downturn demand drop range (%)": f'{d["downturn_drop_min_pct"]}–{d["downturn_drop_max_pct"]}',
        "Downturn duration (months)": f'{d["downturn_duration_min"]}–{d["downturn_duration_max"]}',
        "Emergency expense probability per month (%)": d["emergency_probability_pct"],
        "Emergency expense range (INR)": f'{d["emergency_min"]}–{d["emergency_max"]}',
        "Rent shock probability (%)": d["rent_shock_probability_pct"],
        "Rent increase if shock (%)": d["rent_increase_pct"],
    }
    if r:
        report.update({
            "Simulated survival share (%)": round(r["probability"], 2),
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
            "Month": range(1, int(d["months"]) + 1),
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
    # Normalize session data created by older app versions before any page
    # accesses dictionary keys. This prevents KeyError for missing fields.
    current_details = st.session_state.get("details")
    if not isinstance(current_details, dict):
        current_details = {}
    migrated_details = default_details()
    migrated_details.update(current_details)
    if not migrated_details.get("type"):
        migrated_details["type"] = current_details.get("category", "")
    st.session_state.details = migrated_details

    # Show login/register screen until the user signs in.
    if not st.session_state.logged_in:
        auth_page()
        return

    # Refresh results created by an older simulation model.
    # FIX: older saved workspaces may be missing newer fields (e.g. working
    # capital is None after migration), so validate BEFORE re-simulating.
    # If the saved inputs are incomplete, discard the stale results and send
    # the user to Setup instead of crashing with float(None).
    current_results = st.session_state.results
    if (
        current_results
        and current_results.get("model_version") != MODEL_VERSION
    ):
        details_ok, _msg = validate_business_details(st.session_state.details)
        if details_ok:
            with st.spinner("Updating business simulation model..."):
                st.session_state.results = simulate_business(
                    st.session_state.details,
                    seed=42
                )
        else:
            st.session_state.results = None
            st.session_state.page_to_set = "Setup"
            st.session_state.legacy_notice = True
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
        st.write(f'🏢 {st.session_state.details.get("name") or "Unnamed startup"}')
        st.write(f'📁 {st.session_state.details.get("type") or "Category not selected"}')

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

    # Do not let analytics pages run against an empty or incomplete profile.
    profile_ok, _ = validate_business_details(st.session_state.details)
    if not profile_ok and selected != "Setup":
        if st.session_state.pop("legacy_notice", False):
            st.warning(
                "Your saved workspace was created with an older version of the app "
                "and is missing some inputs. Please complete the form below and "
                "re-run the assessment."
            )
        else:
            st.info("Complete the startup assessment form before opening the analysis pages.")
        onboarding_page()
        return

    # If inputs are valid but there are no results yet, the analysis pages that
    # need results already handle `r is None`, so just route normally.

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
