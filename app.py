# ------------------ IMPORT LIBRARIES ------------------
import streamlit as st
import pandas as pd
import joblib
import re
import dateparser
import os

# ------------------ APP TITLE ------------------
st.set_page_config(page_title="💰 Text-Based Expense Tracker", layout="wide")
st.title("💰 Text-Based Expense Tracker")

# ------------------ LOAD MODEL ------------------
model = joblib.load("expense_category_model.pkl")

# ------------------ INIT CSV ------------------
file = "expenses.csv"
if os.path.exists(file):
    df = pd.read_csv(file)
else:
    df = pd.DataFrame(columns=['Amount','Category','Date','Input'])

# ------------------ FUNCTION TO PARSE EXPENSE ------------------
def parse_expense(text):
    # Extract amount
    amount = re.findall(r'\d+', text)
    amount = float(amount[0]) if amount else 0

    # Predict category using ML model
    category = model.predict([text])[0]

    # Parse date
    date = dateparser.parse(text, settings={'PREFER_DATES_FROM': 'past'})

    return amount, category, date

# ------------------ INPUT EXPENSE ------------------
st.subheader("Enter Your Expense")
text_input = st.text_input("Type your expense here:")

if st.button("💾 Log Expense") and text_input:
    amount, category, date = parse_expense(text_input)

    # Append to DataFrame
    df = pd.concat([df, pd.DataFrame({
        'Amount':[amount],
        'Category':[category],
        'Date':[date],
        'Input':[text_input]
    })], ignore_index=True)
    df.to_csv(file, index=False)

    st.success(f"✅ Logged Expense: {amount} USD | {category} | {date}")
    text_input = ""

# ------------------ SHOW EXPENSE RECORDS ------------------
st.subheader("📊 All Expenses")
st.dataframe(df)

# ------------------ EXPENSE SUMMARY ------------------
st.subheader("📈 Expense Summary by Category")
if not df.empty:
    df['Date'] = pd.to_datetime(df['Date'])
    summary = df.groupby('Category')['Amount'].sum()
    st.bar_chart(summary)

# ------------------ OPTIONAL: Filter by Category ------------------
st.subheader("Filter Expenses")
category_filter = st.selectbox("Select Category", options=['All'] + df['Category'].unique().tolist())
if category_filter != 'All':
    filtered = df[df['Category'] == category_filter]
else:
    filtered = df
st.dataframe(filtered)
