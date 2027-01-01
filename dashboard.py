from main import load_expenses,save_expenses
import streamlit as st
import pandas as pd
import plotly.express as px
from bills import confirm_insurance_payment, load_payments
from savings import (
    load_savings,
    add_contribution,
    get_total_savings,
    get_pot_balance
)
from bills import (
    INSURANCE_AMOUNT,
    next_insurance_payment,
    days_until_insurance
)
from bills import (
    get_motor_tax_settings,
    motor_tax_enabled,
    next_motor_tax_payment,
    confirm_motor_tax_payment
)
from datetime import date
from fuel import (
    load_fuel,
    add_refuel,
    get_consumption,
    get_average_fuel_price,
    get_cost_per_km,
    estimate_journey_cost
)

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
    [data-testid="stAlertContainer"]:has([data-testid="stAlertContentInfo"]) {
    background-color: rgba(167, 139, 250, 0.12) !important;
    }

    [data-testid="stAlertContentInfo"],
    [data-testid="stAlertContentInfo"] p {
        color: #C4B5FD !important;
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

overview, expense_tab, savings, bills, fuel_tab = st.tabs(
    ["Overview", "Expenses", "Savings", "Bills", "Fuel"],
    width = 'stretch'
)

with overview:
    st.subheader("Financial Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Spending", f"€{total_spending:.2f}", border=True)
    col2.metric("Car Savings", f"€{get_total_savings():.2f}", border=True)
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

    st.metric(
        "Total Saved",
        f"€{get_total_savings():.2f}",
        border=True
    )

    st.divider()
    st.subheader("Savings Pots")

    pots = [
        "General",
        "Insurance",
        "Motor Tax",
        "Maintenance",
        "Emergency",
        "NCT"
    ]
    
    cols = st.columns(3)
    for i, pot in enumerate(pots):
        cols[i % 3].metric(
            pot,
            f"€{get_pot_balance(pot):.2f}",
            border=True
        )

    st.divider()
    st.subheader("Add Savings")

    with st.form("savings_form", clear_on_submit=True):
        category = st.selectbox("Savings Pot", pots)

        amount = st.number_input(
            "Amount (€)",
            min_value=0.0,
            step=0.01,
            format="%.2f"
        )

        description = st.text_input("Description")

        submitted = st.form_submit_button("Add Contribution")

        if submitted:
            if amount > 0:
                add_contribution(category, amount, description)
                st.rerun()
            else:
                st.error("Please enter a valid amount.")

with bills:
    st.subheader("Car Insurance")
    st.caption("AA Insurance | Monthly Direct Debit")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Payment",
        f"€{INSURANCE_AMOUNT:.2f}",
        border=True
    )

    col2.metric(
        "Next Payment",
        next_insurance_payment().strftime("%d %b %Y"),
        border=True
    )

    col3.metric(
        "Days Remaining",
        days_until_insurance(),
        border=True
    )
    st.divider()
    st.subheader("Payment Readiness")

    insurance_saved = get_pot_balance("Insurance")
    insurance_remaining = max(INSURANCE_AMOUNT - insurance_saved, 0)
    insurance_progress = min(insurance_saved / INSURANCE_AMOUNT, 1)

    col1, col2 = st.columns(2)

    col1.metric("Currently Saved", f"€{insurance_saved:.2f}", border=True)
    col2.metric("Still Needed", f"€{insurance_remaining:.2f}", border=True)

    st.progress(insurance_progress)
    st.caption(f"{insurance_progress * 100:.1f}% funded")

    if insurance_remaining == 0:
        st.success("Your next insurance payment is fully funded!")
    else:
        st.info(f"Save another €{insurance_remaining:.2f} to cover your next payment.")

        st.divider()
    st.subheader("Savings Plan")

    days_left = days_until_insurance()
    weeks_left = max(days_left / 7, 1)

    weekly_target = insurance_remaining / weeks_left
    daily_target = insurance_remaining / max(days_left, 1)

    col1, col2 = st.columns(2)

    col1.metric("Weekly Savings Target", f"€{weekly_target:.2f}", border=True)
    col2.metric("Daily Savings Target", f"€{daily_target:.2f}", border=True)

    st.divider()
    st.subheader("Payment Management")

    due_date = next_insurance_payment()

    if days_until_insurance() < 0:
        st.warning("Your insurance payment is overdue.")

    confirmed = st.checkbox(
        "I confirm that this payment has left my bank account.",
        key=f"confirm_{due_date.isoformat()}"
    )

    if st.button(
        "Confirm Insurance Payment",
        type="primary",
        disabled=not confirmed or days_until_insurance() > 0
    ):
        if confirm_insurance_payment(due_date):
            st.session_state["payment_success"] = True
            st.rerun()
        else:
            st.error("Unable to record payment.")

    if st.session_state.pop("payment_success", False):
        st.success("Insurance payment successfully recorded!")

    st.divider()
    st.subheader("Motor Tax")

    if not motor_tax_enabled():
        st.info(
            "Motor tax tracking is awaiting configuration."
        )
    else:
        tax_config = get_motor_tax_settings()
        tax_amount = tax_config["amount"]
        tax_due = next_motor_tax_payment()
        tax_days = (tax_due - date.today()).days

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Motor Tax", f"€{tax_amount:.2f}", border=True
        )
        col2.metric(
            "Next Payment",
            tax_due.strftime("%d %b %Y"),
            border=True
        )
        col3.metric(
            "Days Remaining", tax_days, border=True
        )
        tax_saved = get_pot_balance("Motor Tax")
        tax_remaining = max(tax_amount - tax_saved, 0)
        tax_progress = min(max(tax_saved / tax_amount, 0), 1)

        st.markdown("**Payment Readiness**")

        col1, col2 = st.columns(2)

        col1.metric(
            "Currently Saved",
            f"€{tax_saved:.2f}",
            border=True
        )
        col2.metric(
            "Still Needed",
            f"€{tax_remaining:.2f}",
            border=True
        )

        st.progress(tax_progress)
        st.caption(f"{tax_progress * 100:.1f}% funded")

        if tax_remaining == 0:
            st.success("Your motor tax payment is fully funded!")
        else:
            st.info(
                f"Save another €{tax_remaining:.2f} "
                "to cover your motor tax."
            )

        st.markdown("**Savings Plan**")

        tax_weekly = tax_remaining / max(tax_days / 7, 1)
        tax_daily = tax_remaining / max(tax_days, 1)

        col1, col2 = st.columns(2)

        col1.metric(
            "Weekly Savings Target",
            f"€{tax_weekly:.2f}",
            border=True
        )
        col2.metric(
            "Daily Savings Target",
            f"€{tax_daily:.2f}",
            border=True
        )

        st.markdown("**Payment Management**")

        if tax_days < 0:
            st.warning("Your motor tax payment is overdue.")

        tax_confirmed = st.checkbox(
            "I confirm that my motor tax has been paid.",
            key=f"tax_confirm_{tax_due.isoformat()}"
        )

        if st.button(
            "Confirm Motor Tax Payment",
            type="primary",
            disabled=not tax_confirmed or tax_days > 0
        ):
            if confirm_motor_tax_payment(tax_due):
                st.session_state["tax_payment_success"] = True
                st.rerun()
            else:
                st.error("Unable to record motor tax payment.")

        if st.session_state.pop("tax_payment_success", False):
            st.success("Motor tax payment successfully recorded!")
    st.divider()
    st.subheader("Payment History")

    payments = load_payments()

    if not payments:
        st.info("No payments recorded yet.")
    else:
        payment_history = []

        for payment in reversed(payments):
            payment_history.append({
                "Bill": payment["category"],
                "Amount": f"€{payment['amount']:.2f}",
                "Due Date": payment["due_date"],
                "Date Paid": payment["paid_date"],
                "Savings Used": f"€{payment['savings_used']:.2f}",
                "Status": "Paid"
            })

        st.dataframe(
            payment_history,
            hide_index=True,
            use_container_width=True
        )
with fuel_tab:
    st.subheader("Fuel Intelligence")
    st.caption("Understand the cost of every kilometre.")

    fuel_records = load_fuel()
    consumption = get_consumption()
    average_price = get_average_fuel_price()
    cost_per_km = get_cost_per_km()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Fuel Consumption",
        f"{consumption:.2f} L/100km"
        if consumption is not None else "—",
        border=True
    )

    col2.metric(
        "Average Fuel Price",
        f"€{average_price:.2f}/L"
        if average_price is not None else "—",
        border=True
    )

    col3.metric(
        "Cost per Kilometre",
        f"€{cost_per_km:.3f}"
        if cost_per_km is not None else "—",
        border=True
    )

    if consumption is None:
        st.info(
            "Record two full-tank refills and all "
            "partial refills between them to calculate "
            "your fuel consumption."
        )
        st.divider()
    st.subheader("Log Refuelling")

    with st.form("refuel_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        litres = col1.number_input(
            "Litres Added",
            min_value=0.0,
            step=0.01,
            format="%.2f"
        )

        cost = col2.number_input(
            "Total Cost (€)",
            min_value=0.0,
            step=0.01,
            format="%.2f"
        )

        odometer = col1.number_input(
            "Odometer (km)",
            min_value=0,
            step=1
        )

        refuel_date = col2.date_input(
            "Refuelling Date",
            value=date.today(),
            max_value=date.today()
        )

        full_tank = st.checkbox(
            "Filled to a full tank"
        )
        already_recorded = st.checkbox(
            "Already recorded in Expenses",
            help="Select this if you have already logged this purchase."
        )
        submitted = st.form_submit_button(
            "Save Refuelling",
            type="primary"
        )

        if submitted:
            try:
                add_refuel(
                    litres,
                    cost,
                    odometer,
                    full_tank,
                    refuel_date,
                    already_recorded
                )

                st.session_state["fuel_success"] = True
                st.rerun()

            except ValueError as error:
                st.error(str(error))

    if st.session_state.pop("fuel_success", False):
        st.success("Refuelling successfully recorded!")
        st.divider()
    st.subheader("Refuelling History")

    if not fuel_records:
        st.info("No refuelling records yet.")
    else:
        fuel_history = []

        for record in reversed(fuel_records):
            fuel_history.append({
                "Date": record["date"],
                "Litres": f"{record['litres']:.2f} L",
                "Cost": f"€{record['cost']:.2f}",
                "Price/L": f"€{record['cost'] / record['litres']:.3f}",
                "Odometer": f"{record['odometer']:,} km",
                "Full Tank": "Yes" if record["full_tank"] else "No"
            })

        st.dataframe(
            fuel_history,
            hide_index=True,
            use_container_width=True
        )
        st.divider()
    st.subheader("Journey Cost Calculator")
    st.caption("Estimate the fuel cost of your journey.")

    distance = st.number_input(
        "Journey Distance (km)",
        min_value=0.0,
        value=10.0,
        step=1.0
    )

    journey_cost = estimate_journey_cost(distance)

    if journey_cost is None:
        st.info(
            "More refuelling data is needed "
            "to estimate journey costs."
        )
    else:
        st.metric(
            "Estimated Journey Cost",
            f"€{journey_cost:.2f}",
            border=True
        )

        st.caption("Estimated fuel cost only.")