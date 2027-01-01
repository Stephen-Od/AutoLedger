import json
from datetime import date
from savings import get_pot_balance, withdraw_savings
from main import load_expenses, save_expenses
from pathlib import Path

SETTINGS_FILE = Path(__file__).parent / "settings.json"

def load_settings():
    with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)

settings = load_settings()

INSURANCE_AMOUNT = settings["insurance"]["amount"]
INSURANCE_DAY = settings["insurance"]["payment_day"]
INSURANCE_START = date.fromisoformat(
    settings["insurance"]["start_date"]
)


def following_insurance_payment(due_date):
    if due_date.month == 12:
        return date(due_date.year + 1, 1, INSURANCE_DAY)

    return date(due_date.year, due_date.month + 1, INSURANCE_DAY)


def next_insurance_payment():
    due_date = INSURANCE_START

    while is_insurance_paid(due_date):
        due_date = following_insurance_payment(due_date)

    return due_date


def days_until_insurance():
    return (next_insurance_payment() - date.today()).days

PAYMENTS_FILE = "payments.json"


def load_payments():
    try:
        with open(PAYMENTS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_payments(payments):
    with open(PAYMENTS_FILE, "w", encoding="utf-8") as file:
        json.dump(payments, file, indent=4)


def is_insurance_paid(due_date):
    payments = load_payments()

    return any(
        payment["category"] == "Insurance"
        and payment["due_date"] == due_date.isoformat()
        for payment in payments
    )

def confirm_insurance_payment(due_date):
    if is_insurance_paid(due_date):
        return False

    if due_date != next_insurance_payment():
        return False

    if date.today() < due_date:
        return False

    # Deduct available insurance savings
    balance = get_pot_balance("Insurance")
    deduction = min(balance, INSURANCE_AMOUNT)

    if deduction > 0:
        if not withdraw_savings("Insurance", deduction):
            return False

    # Record the expense
    expenses = load_expenses()

    expenses.append({
        "category": "Insurance",
        "amount": INSURANCE_AMOUNT,
        "description": "Monthly insurance payment"
    })

    save_expenses(expenses)

    # Record the completed payment
    payments = load_payments()

    payments.append({
        "category": "Insurance",
        "amount": INSURANCE_AMOUNT,
        "due_date": due_date.isoformat(),
        "paid_date": date.today().isoformat(),
        "savings_used": deduction
    })

    save_payments(payments)

    return True

