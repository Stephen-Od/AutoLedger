import os
from tempfile import TemporaryDirectory
from datetime import date
import savings
from pathlib import Path
import bills
from savings import save_savings, get_pot_balance
from main import load_expenses

original_directory = os.getcwd()

with TemporaryDirectory() as test_directory:
    try:
        os.chdir(test_directory)
        savings.SAVINGS_FILE = Path(test_directory) / "savings.json"
        # Simulate a payment due today
        bills.INSURANCE_START = date.today()
        bills.INSURANCE_AMOUNT = 100.00
        bills.INSURANCE_DAY = date.today().day

        # Create test savings
        save_savings([
            {
                "category": "Insurance",
                "amount": 150.00,
                "description": "Test contribution"
            }
        ])

        due_date = bills.next_insurance_payment()

        print("Starting balance:", get_pot_balance("Insurance"))

        result = bills.confirm_insurance_payment(due_date)

        print("Payment successful:", result)
        print("Remaining savings:", get_pot_balance("Insurance"))
        print("Expenses:", load_expenses())
        print("Next payment:", bills.next_insurance_payment())

        # Attempt a duplicate payment
        duplicate = bills.confirm_insurance_payment(due_date)
        print("Duplicate payment accepted:", duplicate)

        tax_due = date.today()

        result = bills.confirm_bill_payment(
            "Motor Tax",
            200.00,
            tax_due,
            tax_due,
            tax_due.day,
            12,
            "Test motor tax payment"
        )

        assert result is True

        next_tax = bills.next_bill_payment(
            "Motor Tax", tax_due, tax_due.day, 12
        )

        assert next_tax == tax_due.replace(year=tax_due.year + 1)
        print("Motor tax payment test passed")
        print("Next motor tax payment:", next_tax)

    finally:
        os.chdir(original_directory)