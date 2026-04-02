import streamlit as st
import random
import pandas as pd
from sklearn.linear_model import LogisticRegression
import os

# ---------------- ML TRAINING ----------------

data = {
    "amount": [2000, 5000, 70000, 90000, 1500, 65000, 3000, 80000],
    "merchant": [1, 1, 0, 0, 1, 0, 1, 0],
    "fraud": [0, 0, 1, 1, 0, 1, 0, 1]
}

df = pd.DataFrame(data)

X = df[["amount", "merchant"]]
y = df["fraud"]

model = LogisticRegression()
model.fit(X, y)

trusted_merchants = ["Amazon", "Flipkart", "Swiggy"]

# ---------------- STREAMLIT APP ----------------

st.title("AI Fraud Detection System")

# Session state
if "otp" not in st.session_state:
    st.session_state.otp = None

if "show_actions" not in st.session_state:
    st.session_state.show_actions = False

# ---------------- INPUTS ----------------

amount = st.number_input("Enter Transaction Amount", min_value=0)

merchant = st.selectbox(
    "Select Merchant",
    ["Amazon", "Flipkart", "Swiggy", "Known Merchant", "Unfamiliar Merchant"]
)

time = st.slider("Transaction Hour", 0, 23)

location = st.selectbox(
    "Transaction Location",
    ["Usual Location", "New Location"]
)

device = st.selectbox(
    "Device Used",
    ["Registered Device", "New Device"]
)

# ---------------- CHECK TRANSACTION ----------------

if st.button("Check Transaction"):

    risk = 0
    reasons = []

    # Rule-based checks
    if amount > 100000:
        risk += 3
        reasons.append("Extremely high transaction amount")
    elif amount > 10000:
        risk += 2
        reasons.append("High transaction amount")

    if merchant == "Unfamiliar Merchant":
        risk += 1
        reasons.append("Unfamiliar merchant")

    if time < 6 or time > 22:
        risk += 1
        reasons.append("Unusual transaction time")

    if location == "New Location":
        risk += 1
        reasons.append("New location")

    if device == "New Device":
        risk += 1
        reasons.append("New device")

    # ML merchant conversion
    if merchant in trusted_merchants:
        merchant_value = 1
    else:
        merchant_value = 0

    # ML prediction
    new_data = pd.DataFrame([[amount, merchant_value]], columns=["amount", "merchant"])
    prediction = model.predict(new_data)

    if prediction[0] == 1:
        risk += 2
        reasons.append("ML predicts fraud pattern")

    # Fraud score
    score = risk * 20
    st.write(f"Fraud Risk Score: {score}%")

    # Safe / Risk / High Risk
    if risk < 3:
        st.success("✅ Safe Transaction")
        result = 0

    elif risk < 5:
        st.warning("⚠ Risk Transaction")
        for r in reasons:
            st.write("-", r)

        st.session_state.otp = str(random.randint(1000, 9999))
        st.warning(f"Demo OTP: {st.session_state.otp}")
        result = 1

    else:
        st.error("🚨 High Risk Transaction")
        for r in reasons:
            st.write("-", r)

        st.session_state.otp = str(random.randint(1000, 9999))
        st.warning(f"Demo OTP: {st.session_state.otp}")
        result = 1

    # Save history
    new_entry = pd.DataFrame({
        "Amount": [amount],
        "Merchant": [merchant],
        "Result": [result]
    })

    if os.path.exists("transactions.csv"):
        new_entry.to_csv("transactions.csv", mode="a", header=False, index=False)
    else:
        new_entry.to_csv("transactions.csv", index=False)

# ---------------- OTP VERIFICATION ----------------

if st.session_state.otp:
    otp = st.text_input("Enter OTP")

    if st.button("Verify OTP"):

        if otp == st.session_state.otp:
            st.success("✅ OTP Verified - Transaction Allowed")
            st.error("⚠ Suspicious transaction detected after payment")
            st.write("Was this transaction intentional?")

            st.session_state.show_actions = True

        else:
            st.error("❌ Invalid OTP")

# ---------------- ACTION SECTION ----------------

if st.session_state.show_actions:

    action = st.radio(
        "Choose Action",
        [
            "Freeze Account",
            "Request Refund",
            "Report Fraud",
            "This is My Transaction"
        ]
    )

    if st.button("Submit Action"):

        if action == "Freeze Account":
            st.warning("❄️ Account Temporarily Frozen")
            st.write("Further transactions are blocked")
            st.write("Bank security team notified")

        elif action == "Request Refund":
            st.info("↩️ Refund Request Sent")
            st.write("Transaction under review")
            st.write("Amount reversal initiated")

        elif action == "Report Fraud":
            st.error("🚨 Fraud Report Submitted")
            st.write("Complaint registered")
            st.write("Security investigation started")

        elif action == "This is My Transaction":
            st.success("✅ Transaction Confirmed Safe")
            st.write("History updated as trusted")

# ---------------- HISTORY ----------------

st.subheader("Recent Transaction History")

if os.path.exists("transactions.csv"):
    history = pd.read_csv("transactions.csv")
    st.dataframe(history.tail(5))
else:
    st.write("No transaction history yet")