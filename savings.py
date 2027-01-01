
import json
from pathlib import Path
from datetime import date

SAVINGS_FILE = Path(__file__).parent / "savings.json"


def load_savings():
    try:
        with open(SAVINGS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_savings(contributions):
    with open(SAVINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(contributions, file, indent=4)


def add_contribution(category, amount, description):
    if amount <= 0:
        raise ValueError("Amount must be greater than zero")

    contributions = load_savings()

    contribution = {
        "category": category,
        "amount": amount,
        "description": description,
        "date": date.today().isoformat()
    }

    contributions.append(contribution)
    save_savings(contributions)


def get_total_savings():
    contributions = load_savings()

    return sum(
        contribution["amount"]
        for contribution in contributions
    )


def get_pot_balance(category):
    contributions = load_savings()

    return sum(
        contribution["amount"]
        for contribution in contributions
        if contribution["category"] == category
    )
def withdraw_savings(category, amount):
    balance = get_pot_balance(category)

    if amount <= 0 or amount > balance:
        return False

    contributions = load_savings()

    contributions.append({
        "category": category,
        "amount": -amount,
        "description": "Bill payment",
        "date": date.today().isoformat()
    })

    save_savings(contributions)

    return True