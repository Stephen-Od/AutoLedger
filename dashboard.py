from main import load_expenses,save_expenses

import streamlit as st

st.set_page_config(
    page_title="AutoLedger",
    page_icon="🚘",
    layout="wide"
)

expenses = load_expenses()

total_spending = sum(expense["amount"] for expense in expenses)
total_expenses = len(expenses)

st.title("AutoLedger")
st.caption("Your personal vehicle finance dashboard")

st.divider()

st.subheader("Financial Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Spending", f"€{total_spending:.2f}")
col2.metric("Car Savings", "€0.00")
col3.metric("Total Expenses", total_expenses)

st.divider()

st.subheader("Expense History")

if expenses:
    st.dataframe(expenses, hide_index=True)
else:
    st.info("No expenses recorded yet.")

st.divider()

st.subheader("Add Expense")

with st.form("expense_form", clear_on_submit=True):

    category = st.selectbox(
        "Category",
        ["Fuel", "Insurance", "Maintenance", 
         "Motor Tax", "NCT", "Parking", "Other"]
    )

    amount = st.number_input(
        "Amount (€)",
        min_value=0.0,
        step=0.01,
        format="%.2f"
    )

    description = st.text_input("Description")

    submitted = st.form_submit_button("Add Expense")


if submitted:
    if amount > 0:
        expense = {
            "category": category,
            "amount": amount,
            "description": description
        }

        expenses.append(expense)
        save_expenses(expenses)

        st.rerun()

    else:
        st.error("Please enter an amount greater than zero.")
