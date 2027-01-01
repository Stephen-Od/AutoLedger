import json
from pathlib import Path
from datetime import date
from math import isfinite
from main import load_expenses, save_expenses

FUEL_FILE = Path(__file__).parent / "fuel.json"


def load_fuel():
    try:
        with open(FUEL_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_fuel(records):
    with open(FUEL_FILE, "w", encoding="utf-8") as file:
        json.dump(records, file, indent=4)


def add_refuel(
    litres, cost, odometer, full_tank,
    refuel_date=None, already_recorded=False
):
    if not all(isfinite(value) for value in (litres, cost, odometer)):
        raise ValueError("Invalid numerical value")

    if litres <= 0 or cost <= 0 or odometer < 0:
        raise ValueError("Invalid fuel entry")

    records = load_fuel()
    entry_date = (refuel_date or date.today()).isoformat()

    if records and odometer < records[-1]["odometer"]:
        raise ValueError("Odometer cannot decrease")

    if records and entry_date < records[-1]["date"]:
        raise ValueError("Enter refuelling records in date order")

    entry = {
        "date": entry_date,
        "litres": litres,
        "cost": cost,
        "odometer": odometer,
        "full_tank": full_tank
    }

    if entry in records:
        raise ValueError("This refuelling is already recorded")

    records.append(entry)
    save_fuel(records)

    if not already_recorded:
        expenses = load_expenses()

        expenses.append({
            "category": "Fuel",
            "amount": cost,
            "description": f"Refuelling - {litres:.2f} L",
            "date": entry_date
        })

        save_expenses(expenses)
def get_consumption():
    records = load_fuel()

    previous_full = None
    total_distance = 0
    total_litres = 0
    litres_since_full = 0

    for record in records:
        if previous_full is not None:
            litres_since_full += record["litres"]

        if record["full_tank"]:
            if previous_full is not None:
                distance = (
                    record["odometer"]
                    - previous_full["odometer"]
                )

                if distance > 0:
                    total_distance += distance
                    total_litres += litres_since_full

            previous_full = record
            litres_since_full = 0

    if total_distance == 0:
        return None

    return (total_litres / total_distance) * 100


def get_average_fuel_price():
    records = load_fuel()

    total_litres = sum(r["litres"] for r in records)
    total_cost = sum(r["cost"] for r in records)

    if total_litres == 0:
        return None

    return total_cost / total_litres


def get_cost_per_km():
    consumption = get_consumption()
    fuel_price = get_average_fuel_price()

    if consumption is None or fuel_price is None:
        return None

    return (consumption / 100) * fuel_price


def estimate_journey_cost(distance):
    if not isfinite(distance) or distance < 0:
        raise ValueError("Invalid journey distance")

    cost_per_km = get_cost_per_km()

    if cost_per_km is None:
        return None

    return distance * cost_per_km