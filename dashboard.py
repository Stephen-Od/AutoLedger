from main import load_expenses,save_expenses
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="AutoLedger",
    page_icon="🚘",
    layout="wide"
)

st.markdown("""
<style>
    [data-testid="stTabs"] [role="tablist"] {
        display: flex !important;
        width: 100% !important;
        gap: 0 !important;
    }

    [data-testid="stTab"] {
        flex: 1 1 0 !important;
        justify-content: center !important;
        min-width: 0 !important;
        height: 50px !important;
    }

    [data-testid="stTab"] p {
        font-size: 16px;
        font-weight: 500;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

expenses = load_expenses()

total_spending = sum(expense["amount"] for expense in expenses)
total_expenses = len(expenses)

fuel_spending = sum(
    expense["amount"]
    for expense in expenses
    if expense["category"] == "Fuel"
)

st.title("AutoLedger")
st.caption("Your personal vehicle finance dashboard")

st.divider()

overview, expense_tab, savings = st.tabs(
    ["Overview", "Expenses", "Savings"],
    width = 'stretch'
)

with overview:
    st.subheader("Financial Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Spending", f"€{total_spending:.2f}", border=True)
    col2.metric("Car Savings", "€0.00", border=True)
    col3.metric("Total Expenses", total_expenses, border=True)
    col4.metric("Fuel Spending", f"€{fuel_spending:.2f}", border=True)


    st.divider()

    st.subheader("Spending Breakdown")

    if expenses:
        df = pd.DataFrame(expenses)

        breakdown = df.groupby("category")["amount"].sum().reset_index()

        fig = px.pie(
            breakdown,
            names="category",
            values="amount",
            hole=0.65,
            color_discrete_sequence=[
                "#A78BFA",
                "#7C3AED",
                "#6366F1",
                "#38BDF8",
                "#34D399",
                "#F59E0B",
                "#F472B6"
            ]
        )

        fig.update_layout(
            paper_bgcolor="#13151B",
            plot_bgcolor="#13151B",
            font_color="#F1F1F5",
            height=350,
            margin=dict(t=20, b=20, l=20, r=20),
            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.1
            ),
            annotations=[
                dict(
                    text=f"<b>€{total_spending:.2f}</b><br>Total spending",
                    x=0.5,
                    y=0.5,
                    font_size=18,
                    showarrow=False
                )
            ]
        )

        fig.update_traces(textinfo="none")

        st.plotly_chart(fig, width="stretch")

    else:
        st.info("Add expenses to view your spending breakdown.")


with expense_tab:
    st.subheader("Expense History")

    if expenses:
        st.dataframe(
            expenses,
            hide_index=True,
            width="stretch",
            column_config={
                "category": "Category",
                "amount": st.column_config.NumberColumn(
                    "Amount",
                    format="€%.2f",
                    alignment="left"
                ),
                "description": "Description"
            }
        )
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


    st.divider()
    st.subheader("Delete Expense")

    if expenses:
        selected = st.selectbox(
            "Select an expense to delete",
            options=range(len(expenses)),
            format_func=lambda i: (
                f"{expenses[i]['category']} - "
                f"€{expenses[i]['amount']:.2f} - "
                f"{expenses[i]['description']}"
            )
        )

        confirmed = st.checkbox("Confirm deletion")

        if st.button("Delete Expense", disabled=not confirmed):
            expenses.pop(selected)
            save_expenses(expenses)
            st.rerun()

    else:
        st.info("No expenses available to delete.")

with savings:
    st.subheader("Car Savings")

    st.metric("Total Saved", "€0.00")

    st.info("Savings functionality coming soon.")