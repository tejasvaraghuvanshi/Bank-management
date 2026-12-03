"""PyBank: a Streamlit front end for a simple banking system.

Run locally:  streamlit run app.py
"""
import hashlib
import hmac
import json
import random
import secrets
import string
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_FILE = Path(__file__).with_name("data.json")
MAX_TXN = 10_000  # maximum amount per deposit or withdrawal
MAX_FAILED_LOGINS = 5

st.set_page_config(page_title="PyBank", page_icon="🏦", layout="centered")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700&display=swap');
h1, h2, h3, .bal { font-family: 'Sora', sans-serif !important; letter-spacing: -0.01em; }
.block-container { max-width: 760px; padding-top: 2.5rem; }
.brand { font-family: 'Sora', sans-serif; font-weight: 700; font-size: 2rem; color: #12263A; margin: 0; }
.tagline { color: #5B6B7B; margin: 0 0 1.5rem 0; }
.acct-card {
    background: #12263A; color: #F4F6F8; border-radius: 18px;
    padding: 1.6rem 1.8rem; margin: 0.5rem 0 1.5rem 0;
}
.acct-card .lbl { color: #9FB3C8; font-size: 0.9rem; }
.acct-card .bal { font-size: 2.6rem; font-weight: 600; margin: 0.2rem 0 1rem 0; }
.acct-card .row { display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.5rem; }
.acct-card .row span:first-child { color: #9FB3C8; }
.acct-card code { background: rgba(255,255,255,0.12); color: #F4F6F8; padding: 2px 8px; border-radius: 6px; }
div.stButton > button, div[data-testid="stFormSubmitButton"] > button { border-radius: 10px; font-weight: 600; }
</style>
""",
    unsafe_allow_html=True,
)


# ----------------------------------------------------------------- storage
def load_data() -> list:
    try:
        return json.loads(DATA_FILE.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_data(data: list) -> None:
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2))
    tmp.replace(DATA_FILE)  # atomic swap so the file is never half-written


# ---------------------------------------------------------------- security
def hash_pin(pin: str, salt: str | None = None) -> str:
    salt = salt or secrets.token_hex(8)
    digest = hashlib.sha256((salt + pin).encode()).hexdigest()
    return f"{salt}${digest}"


def check_pin(stored, pin: str) -> bool:
    if isinstance(stored, int):  # accounts created by the original console app
        return str(stored) == pin
    salt = str(stored).split("$")[0]
    return hmac.compare_digest(hash_pin(pin, salt), str(stored))


def generate_account_no(data: list) -> str:
    existing = {u["accountNo."] for u in data}
    while True:
        number = "AC" + "".join(random.choices(string.digits, k=8))
        if number not in existing:
            return number


def find_user(data: list, account_no: str):
    return next((u for u in data if u["accountNo."] == account_no), None)


# ----------------------------------------------------------------- helpers
def money(value) -> str:
    return f"₹{value:,}"


def add_txn(user: dict, kind: str, amount: int) -> None:
    user.setdefault("transactions", []).append(
        {
            "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "type": kind,
            "amount": amount,
            "balance": user["balance"],
        }
    )


def flash(kind: str, message: str) -> None:
    st.session_state["flash"] = (kind, message)


def show_flash() -> None:
    if "flash" in st.session_state:
        kind, message = st.session_state.pop("flash")
        getattr(st, kind)(message)


def valid_pin(pin: str) -> bool:
    return pin.isdigit() and len(pin) == 4


def valid_contact(contact: str) -> bool:
    return contact.isdigit() and len(contact) == 10


st.session_state.setdefault("account_no", None)
st.session_state.setdefault("failed_logins", 0)


# --------------------------------------------------------- signed-out view
def auth_view(data: list) -> None:
    st.markdown('<p class="brand">PyBank</p>', unsafe_allow_html=True)
    st.markdown(
        '<p class="tagline">Open an account, move money, and review your history.</p>',
        unsafe_allow_html=True,
    )
    show_flash()

    tab_in, tab_new = st.tabs(["Sign in", "Open an account"])

    with tab_in:
        with st.form("signin"):
            acc = st.text_input("Account number", placeholder="AC12345678")
            pin = st.text_input("PIN", type="password", max_chars=4)
            go = st.form_submit_button("Sign in", type="primary", use_container_width=True)
        if go:
            if st.session_state.failed_logins >= MAX_FAILED_LOGINS:
                st.error("Too many failed attempts. Reload the page to try again.")
            else:
                user = find_user(data, acc.strip())
                if user and check_pin(user["pin"], pin):
                    st.session_state.account_no = user["accountNo."]
                    st.session_state.failed_logins = 0
                    st.rerun()
                else:
                    st.session_state.failed_logins += 1
                    st.error("Account number or PIN is incorrect.")

    with tab_new:
        with st.form("create"):
            name = st.text_input("Full name")
            c1, c2 = st.columns(2)
            age = c1.number_input("Age", min_value=1, max_value=120, value=18)
            contact = c2.text_input("Mobile number", max_chars=10, placeholder="10 digits")
            email = st.text_input("Email")
            p1, p2 = st.columns(2)
            pin = p1.text_input("Choose a 4-digit PIN", type="password", max_chars=4)
            pin2 = p2.text_input("Confirm PIN", type="password", max_chars=4)
            go = st.form_submit_button("Open account", type="primary", use_container_width=True)
        if go:
            errors = []
            if not name.strip():
                errors.append("Enter your full name.")
            if age < 18:
                errors.append("You must be 18 or older to open an account.")
            if not valid_contact(contact):
                errors.append("Mobile number must be exactly 10 digits.")
            if "@" not in email or "." not in email:
                errors.append("Enter a valid email address.")
            if not valid_pin(pin):
                errors.append("PIN must be exactly 4 digits.")
            elif pin != pin2:
                errors.append("The two PINs do not match.")
            if errors:
                for e in errors:
                    st.error(e)
            else:
                acc_no = generate_account_no(data)
                data.append(
                    {
                        "name": name.strip(),
                        "age": int(age),
                        "contact": contact,
                        "email": email.strip(),
                        "pin": hash_pin(pin),
                        "accountNo.": acc_no,
                        "balance": 0,
                        "transactions": [],
                    }
                )
                save_data(data)
                st.session_state.account_no = acc_no
                st.session_state.new_account = True
                st.rerun()


# ----------------------------------------------------------- dashboard view
def dashboard_view(data: list, user: dict) -> None:
    top_l, top_r = st.columns([4, 1])
    top_l.markdown('<p class="brand">PyBank</p>', unsafe_allow_html=True)
    if top_r.button("Sign out", use_container_width=True):
        st.session_state.account_no = None
        st.rerun()

    if st.session_state.pop("new_account", False):
        st.success(
            f"Account opened. Your account number is **{user['accountNo.']}**. "
            "Save it, you need it to sign in."
        )
    show_flash()

    st.markdown(
        f"""
<div class="acct-card">
  <div class="lbl">Available balance</div>
  <div class="bal">{money(user['balance'])}</div>
  <div class="row"><span>{user['name']}</span><span>Account <code>{user['accountNo.']}</code></span></div>
</div>
""",
        unsafe_allow_html=True,
    )

    t_dep, t_wd, t_hist, t_prof, t_close = st.tabs(
        ["Deposit", "Withdraw", "History", "Profile", "Close account"]
    )

    with t_dep:
        with st.form("deposit", clear_on_submit=True):
            amt = st.number_input(
                "Amount to deposit (₹)", min_value=0, max_value=MAX_TXN, step=100, value=0,
                help=f"Up to {money(MAX_TXN)} per deposit.",
            )
            go = st.form_submit_button("Deposit", type="primary")
        if go:
            if amt <= 0:
                st.error("Enter an amount greater than ₹0.")
            else:
                user["balance"] += int(amt)
                add_txn(user, "Deposit", int(amt))
                save_data(data)
                flash("success", f"Deposited {money(int(amt))}.")
                st.rerun()

    with t_wd:
        with st.form("withdraw", clear_on_submit=True):
            amt = st.number_input(
                "Amount to withdraw (₹)", min_value=0, max_value=MAX_TXN, step=100, value=0,
                help=f"Up to {money(MAX_TXN)} per withdrawal.",
            )
            go = st.form_submit_button("Withdraw", type="primary")
        if go:
            if amt <= 0:
                st.error("Enter an amount greater than ₹0.")
            elif amt > user["balance"]:
                st.error(f"Your balance is {money(user['balance'])}, which is less than {money(int(amt))}.")
            else:
                user["balance"] -= int(amt)
                add_txn(user, "Withdrawal", int(amt))
                save_data(data)
                flash("success", f"Withdrew {money(int(amt))}.")
                st.rerun()

    with t_hist:
        txns = user.get("transactions", [])
        if not txns:
            st.info("No transactions yet. Make a deposit to get started.")
        else:
            df = pd.DataFrame(txns[::-1])
            df.columns = ["Date", "Type", "Amount (₹)", "Balance after (₹)"]
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.download_button(
                "Download as CSV", df.to_csv(index=False), "transactions.csv", "text/csv"
            )

    with t_prof:
        st.caption("Your account number and balance cannot be changed.")
        with st.form("profile"):
            name = st.text_input("Full name", value=user["name"])
            c1, c2 = st.columns(2)
            age = c1.number_input("Age", min_value=1, max_value=120, value=int(user["age"]))
            contact = c2.text_input("Mobile number", value=str(user["contact"]), max_chars=10)
            email = st.text_input("Email", value=user["email"])
            new_pin = st.text_input("New PIN (leave empty to keep your current PIN)", type="password", max_chars=4)
            go = st.form_submit_button("Save changes", type="primary")
        if go:
            errors = []
            if not name.strip():
                errors.append("Name cannot be empty.")
            if age < 18:
                errors.append("Age must be 18 or older.")
            if not valid_contact(contact):
                errors.append("Mobile number must be exactly 10 digits.")
            if "@" not in email or "." not in email:
                errors.append("Enter a valid email address.")
            if new_pin and not valid_pin(new_pin):
                errors.append("PIN must be exactly 4 digits.")
            if errors:
                for e in errors:
                    st.error(e)
            else:
                user.update(name=name.strip(), age=int(age), contact=contact, email=email.strip())
                if new_pin:
                    user["pin"] = hash_pin(new_pin)
                save_data(data)
                flash("success", "Profile updated.")
                st.rerun()

    with t_close:
        with st.form("close"):
            st.warning("Closing your account permanently deletes your balance and history.")
            pin = st.text_input("Enter your PIN to confirm", type="password", max_chars=4)
            sure = st.checkbox("I understand this cannot be undone")
            go = st.form_submit_button("Close my account")
        if go:
            if not sure:
                st.error("Tick the box to confirm.")
            elif not check_pin(user["pin"], pin):
                st.error("Incorrect PIN.")
            else:
                data.remove(user)
                save_data(data)
                st.session_state.account_no = None
                flash("success", "Your account has been closed.")
                st.rerun()


# -------------------------------------------------------------------- main
data = load_data()
current = find_user(data, st.session_state.account_no) if st.session_state.account_no else None

if current:
    dashboard_view(data, current)
else:
    st.session_state.account_no = None
    auth_view(data)