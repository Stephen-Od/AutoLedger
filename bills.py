import json
from datetime import date
from calendar import monthrange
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


def following_payment(due_date, payment_day, interval_months):
    month_index = due_date.month - 1 + interval_months

    year = due_date.year + month_index // 12
    month = month_index % 12 + 1

    last_day = monthrange(year, month)[1]
    day = min(payment_day, last_day)

    return date(year, month, day)


def following_insurance_payment(due_date):
    return following_payment(due_date, INSURANCE_DAY, 1)


def next_bill_payment(category, start_date, payment_day, interval_months):
    due_date = start_date

    while is_bill_paid(category, due_date):
        due_date = following_payment(
            due_date,
            payment_day,
            interval_months
        )

    return due_date


def next_insurance_payment():
    return next_bill_payment(
        "Insurance",
        INSURANCE_START,
        INSURANCE_DAY,
        1
    )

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


def is_bill_paid(category, due_date):
    payments = load_payments()

    return any(
        payment["category"] == category
        and payment["due_date"] == due_date.isoformat()
        for payment in payments
    )


def is_insurance_paid(due_date):
    return is_bill_paid("Insurance", due_date)

def confirm_bill_payment(
    category, amount, due_date, start_date,
    payment_day, interval_months, description
):
    if amount <= 0:
        return False

    if is_bill_paid(category, due_date):
        return False

    if due_date != next_bill_payment(
        category, start_date, payment_day, interval_months
    ):
        return False

    if date.today() < due_date:
        return False

    # Deduct available savings
    balance = get_pot_balance(category)
    deduction = min(balance, amount)

    if deduction > 0:
        if not withdraw_savings(category, deduction):
            return False

    # Record the expense
    expenses = load_expenses()

    expenses.append({
        "category": category,
        "amount": amount,
        "description": description
    })

    save_expenses(expenses)

    # Record the completed payment
    payments = load_payments()

    payments.append({
        "category": category,
        "amount": amount,
        "due_date": due_date.isoformat(),
        "paid_date": date.today().isoformat(),
        "savings_used": deduction
    })

    save_payments(payments)

    return True


def confirm_insurance_payment(due_date):
    return confirm_bill_payment(
        "Insurance",
        INSURANCE_AMOUNT,
        due_date,
        INSURANCE_START,
        INSURANCE_DAY,
        1,
        "Monthly insurance payment"
    )
def get_motor_tax_settings():
    return load_settings().get("motor_tax", {})


def motor_tax_enabled():
    config = get_motor_tax_settings()
    return (
        config.get("enabled", False)
        and config.get("amount") is not None
        and config.get("start_date") is not None
    )


def next_motor_tax_payment():
    if not motor_tax_enabled():
        return None

    config = get_motor_tax_settings()
    start_date = date.fromisoformat(config["start_date"])

    return next_bill_payment(
        "Motor Tax",
        start_date,
        start_date.day,
        config["interval_months"]
    )


def confirm_motor_tax_payment(due_date):
    if not motor_tax_enabled():
        return False

    config = get_motor_tax_settings()
    start_date = date.fromisoformat(config["start_date"])

    return confirm_bill_payment(
        "Motor Tax",
        config["amount"],
        due_date,
        start_date,
        start_date.day,
        config["interval_months"],
        "Motor tax payment"
    )
    